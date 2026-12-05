# Review of wave 3 (lead of B-emd-gw, batch 2a, 2026-11-20 night)

Scope: the packages that finished since the last lead session (2026-11-15, end of wave 2):
wave 2b `note` (v1), `stage/G1/verifier2`, `waves` (its wave-2b part and the x10 check of
round 1); wave 3a `population` (its session ended with status partial); round 1 of wave 3
`note` (v2, whose last outputs were stranded by the cut of 14:35 and are committed now) and
`stage/G1/verifier3` (finished in batch 1). Packages still in progress are not reviewed
here; what they hold and what remains is in `HANDOFF.md`: `first_source` (second-round
results committed; the round-3 analyses of the particle and mesh legs ran unattended),
`waves` round 1 (F2 and the step test ran, not analysed; the gauge module of gw_diag is
uncommitted), `flrw_conv`, `shear`.

Method: the lead's checks are in `review_wave3/JOURNAL.md` (predictions L1-L3 committed in
ecb32b71 before the runs), runs B-20261121-063617-6183015 (L1, L2) and
B-20261121-063835-826c461 (L2b), scripts in `review_wave3/scripts/`, results and figure in
`review_wave3/{results,figs}/` (looked at). I read the helpers' reports first, so this is a
recheck of the artefacts, not a blind one. Two of my three predictions failed (L2, L3) and
one held with a marginal exception (L1); all are on record.

## Housekeeping done in this session

- Seven runs of round 1 had ended unattended with exit 0 and were never closed; closed with
  `nrpic-run finish` (manifests and checksums): B-20261120-222841-acfe21d (card job 4745),
  -222849-3b921b7, -222849-e5673dc, -222955-c8e16e3 (card job 4746), -223006-24448ac,
  -223236-e213594, -223241-f1efd4f. Their outputs are not analysed (packages in progress).
- note v2 outputs committed (e1773add) after `cmp` of all 28 figure and table files against
  run B-20261120-223319-cc5320d (0 differences).
- Erratum appended to `REVIEW-wave2.md` (note helper's Request 5); `newton_tests/README.md`
  names the measure behind "1.3e-15 L" (verifier2's request 3).

## Per package

### stage/G1/verifier3 (G1 criterion 1 and the spatial-gauge piece)

Confirmed by the lead:
- Its committed results equal the registered outputs (v3_summary.json against run
  B-20261121-030121-58fe5dc, byte for byte).
- Every last-dump TT error it gives for F (N = 16-64) and X (N = 16-64, x10) agrees with the
  waves package to 1 per cent or better, except the X plus amplitude at N = 48, 64 (x1) and
  the F cross amplitude at N = 64 (1.07 per cent, 3.4e-10 absolute, round-off level)
  (L1; `review_wave3/figs/lw3_crit1.png`).
- Its criterion-1 verdict: both set-ups recover amplitude, phase and both polarizations of
  the exact waves with the errors the code's operators predict; the two diagnostics agree to
  6.4e-11 (F, forward combination) and 2.4e-8 (X).

Not confirmed / corrected:
- Its item X1 ("the README's plus amplitudes 4.362e-7, 1.538e-7 at N = 48, 64 are not
  confirmed; mine are 4.2346e-7, 1.3775e-7"): a third reading by the lead from the raw dumps
  (L2) gives 1.53836e-7 at N = 64, the waves value to 1e-6 of itself; verifier3's own
  projection route gives the same complex amplitude to 2e-16 (L2b). The difference is a
  definition: verifier3's summary keeps only the part of the mode in phase with the exact
  cos(K.x) (`v3_summary.py` lines 99-112) and reports the rest as "spatial quadrature"
  (plus: 7.2e-9, 1.27e-8, 1.61e-8 at N = 32, 48, 64; x10: 1.75e-9; cross 2.4e-13), which
  equals the waves-minus-verifier difference at every N. Both are right for their
  definition; neither is the truncation error, which is the cross value 1.399e-7 and the x10
  value of both polarizations (1.40e-7 to 1.42e-7). Its statement "plus and cross moduli agree
  to 2e-9" holds for the in-phase part only.
- What the track does with each of its items:

| Item | Verdict of verifier3 | Track's action |
|---|---|---|
| F5 / criterion paragraph: spectral Weyl vs TT "1.2e-11" | NOT CONFIRMED AS WORDED (6.0-6.4e-11 in its evaluation; forward combination only; h alone differs by theta^6/1120) | accepted; stage/G1 states "<= 6.4e-11 for the forward combination"; waves/README and ledger row 168 to say "forward combination" (owed by the next waves and note sessions, HANDOFF) |
| X1 plus amplitudes at N = 48, 64 | NOT CONFIRMED AS WORDED | resolved above: definition (complex modulus vs in-phase part); the README values stand as moduli, labelled rounding-limited; stage/G1 quotes the cross and x10 values as the truncation error |
| F2, F4, X2, X3: Weyl-6 levels depend on the stencil construction | CONFIRMED IN PART | accepted; the construction (gw_diag's sixth-order curvature) is to be stated next to the numbers (waves, next session) |
| X5, X6, X8, N1, N3: integrator attribution, background-error offset | CONFIRMED IN PART | the step test XS (run B-20261120-222841-acfe21d and -222849-e5673dc, done, not analysed) tests X6 and X8 directly; next waves session |
| N4, A1, the 2S predictor, F2, XS, AthenaK's own Psi_4 | NOT CHECKED | listed as open in stage/G1/OPEN.md; none is needed for criterion 1 as worded |
| Ledger row 101 (kinetic/gradient 0.00821) | NOT CONFIRMED AS WORDED (0.0088 over all dumps; driven shift 0.018) | accepted; note v3 changes the row (ledger.py, run_all, recompile) |
| Ledger rows 118-119 | CONFIRMED (reduction factors to 1 per cent); normalization s undefined | accepted; note v3 defines s and adds the direct-map row (residual 2.3e-5 to 2.7e-3) |
| Rows 120-125, eps = 0.1, 0.3 in rows 116-117 | NOT CHECKED | open for the G2 verifier |
| Its failed predictions P3.5, P4.5, P4.7 | on record in its JOURNAL | nothing to do |
| V4 residual after the gauge piece above the third-order estimate | [JUDGEMENT], untested | open item of G2 (gauge leg); RISKS R4 |
| Future scans in double-precision bin | request | adopted: the delta = 0.0025 and round-3 decks already write `dbin`; flrw_conv and population decks to do the same |

### waves (wave 2b, and the x10 check of round 1)

Confirmed: the committed final_results.json and x10_64_results.json equal their registered
outputs; their numbers agree with verifier3 (above) and, for X at N = 64, with the lead's
third reading to 1e-6 relative (plus and cross, x1 and x10; polarization-ratio errors
-1.0792e-7 in argument and -1.3947e-8 in modulus at x1, -1.094e-8 and -1.449e-9 at x10).
The x10 prediction (journal 2026-11-20 22:15) held: the plus excess falls 8.1-8.4 times, the
polarization-ratio errors 9.86 and 9.62 times; the plus excess of X at N >= 48 is rounding
in the data (1/A), not an artefact of either processing.
Not confirmed: nothing beyond the verifier's wording items. Defects: README still lists the
x10 check as pending and carries the two wordings above (small; owed by the waves session
that closes round 1, because the package is in progress).

### note (v1 of wave 2b and v2 of round 1)

Confirmed: figures and tables of v2 equal the outputs of registered run
B-20261120-223319-cc5320d (28 of 28); main.pdf has 21 pages; fig_waves.png and fig_r2.png
looked at; the note's numbers for criterion 1 agree with both readings (its ledger copies
the waves results). v1's recomputations (0.224, 0.222, 0.435 per cent; 32 vs 64 at most
0.086 per cent for 5 <= a <= 40) agree with verifier2's compare.json.
Not confirmed / to change in v3: ledger row 168 ("forward combination"), row 101 (0.0088),
rows 118-119 (define s; direct-map row); no reviewer subagent read v1 or v2 (the new-paper
procedure's step 4 does not apply to an edited draft). The note PDF is 1.15 MB, above the
1 MB guideline of the batch; it was tracked at 1.09 MiB before (request to orch).

### stage/G1/verifier2 (wave 2b; G1 runs of wave 2)

Confirmed: its numbers for NOT CONFIRMED item 2 (1.02 per cent at a = 75.8 for eps = 1;
1.9 per cent for the driven shift at a = 80) are in its compare.json; the note's linearity
row (0.000497, 0.00213) matches its item 1. Its twelve confirmed claims were not redone.
Track's action on its three NOT CONFIRMED items: (1) "linear in eps to 0.05 per cent" holds
for eps 0.1 against 0.3; eps = 1 departs by 0.2 per cent (fourth order): stage/G1 states it;
first_source/README to be reworded (owed, package in progress); (2) "32^3 and 64^3 agree to
0.5 per cent up to a = 80" is not a bound for eps = 1 (1.02 per cent at a = 75.8) or the
driven shift (1.9 per cent): stage/G1 states it; first_source/README owed; (3) plane symmetry
"1.3e-15 L": newton_tests/README now names the measure (done).

### population (wave 3a, partial; G3 design)

Confirmed: P3, P7, P9 numbers as reported (compare.json); figures looked at. The factor 3
of 2312.12499 (line 581: delta = (6/5)(a/a_hor) R; line 324 with the matter-era Poisson
relation gives (2/5)) is confirmed as a reading (L3; my prediction of a factor two failed).
Corrected: P5 mass ratios run to +14.3 per cent, not +12 (report). Figure defects: the legend
of pop_gw_fid.png covers the red curve; the square marked "halos of a = 20" sits at a = 30.
Open (not reviewed, not run): full-GR timing at 128^3 and 256^3 (0.3 card-hours), L = 8
initial data at three amplitudes (release core-v0.4 now has `<particles> id_solve` on uniform
meshes; whether it serves periodic cosmology data is to be read in its READY entry), the
G3 run list.

### first_source round 2 (results committed on 2026-11-19, used by note v2)

Not reviewed independently by the lead. The note's second reading (N13-N15, own s g, same
windows) reproduces the jittered-null, delta = 0.0025 and rerun numbers to 2e-12 relative,
which checks reference and bookkeeping, not the method; an independent verifier of the
second-round legs is G2 work.

# Batch 4a (lead of B-emd-gw, 2026-11-21 07:45-, PST)

Scope: the three packages finished since the lead session of batch 2a: `first_source`
round 3 (batch 2b), `waves` round 1 (batch 3), `stage/G1/verifier_c18` (batch 3). Still in
progress and not reviewed: `flrw_conv`, `shear`, `population` (HANDOFF.md). Method: the
helpers' reports were read first, so this is a recheck of the artefacts, not a blind one.
Predictions L4-L7 were committed (9015cd1f) before the runs; outcomes in
`review_wave3/JOURNAL.md` (2026-11-21T15:55Z); runs B-20261121-154933-a79da09 (L4, L5, with
verifier3's reader, TT projector and exact solutions, not the waves code),
B-20261121-155017-9aec47a (L6), B-20261121-155045-343bee1 (L7). All four predictions held.
Housekeeping: no stranded file; the worktree was clean at the start; no run was open.

## waves round 1 (F2, XS, x10, gw_diag gauge and reader modules)

Confirmed by the lead (L4, L5; figure `lw4_waves.png` of run -154933-a79da09, looked at):
- F2 (k = 2 pi (1,2,0)): with verifier3's code the last-dump TT amplitude and phase errors are
  the waves values to <= 2.9e-4 relative (amplitude at N = 64) and <= 1.7e-9 (phase); orders
  6.73/6.80/6.73 and 5.51/5.15/4.83 reproduced to the third digit. The comparison with the
  whole-Z4c symbol model (<= 0.12 per cent) was not redone (the model is waves' own).
- XS: the cross errors at dt_expansion = 0.001 (N = 16-64) are the waves values to <= 4e-5
  relative; with verifier3's own e(0.01) the time part at N = 64 is 1.42992e-7 (amplitude) and
  2.57038e-7 (phase), the waves numbers. XS-1 and XS-2 hold.
- The x10 outcome (plus excess at N >= 48 is rounding) was confirmed in batch 2a.
- gw_diag gauge module: equal to first_source's functions bit for bit (run
  B-20261121-125606-e2ebf60, ratio 1.1e-13 ... 7.2e-8 of G_tot to raw rms are the module's own
  numbers); tests 26 pass, 2 skip (as reported; not rerun).
Failed predictions on record (waves/JOURNAL.md): F2-4 per dump (Gamma at +k hits a floor of
1e-15 to 1e-14 at the nodes), XS-3 bound at N = 64 (2.76e-10 against 2e-10), XS-4 (the plus
rounding does not grow with the number of steps). Open, not blocking: the small-step
spectral-Weyl vs TT residual (6e-11, spikes 2.8e-10) is unexplained.
Verdict: G1 criterion 1 met for F, F2 and X with no open sub-item [lead's judgement, checked].

## first_source round 3 (P11-P14 at 32^3, P12, P13, the (1 + eps^2) test, P16')

Confirmed: the registered analyses rerun from their registered inputs give byte-identical
summaries (L6: conv_compare 142 values, p16_compare 137, none differs); this checks
reproducibility, not the method. The method-independent check is verifier_c18's (own code):
P12 7.76e-5, 7.44e-5, 3.35e-5, 2.51e-4; the (1 + eps^2) numbers; P16' D = 0.994, 0.856, 0.275.
Figures r2_conv_eps1.png and r2_p16_nowave_64.png looked at: as the README says.
Not confirmed independently: P16' per-shell fractions, (iv), (v); the 32^3 run without the
wave; P11 and P14 at 32^3 beyond the (1 + eps^2) numbers (verifier_c18's list).
Corrected (small): the P13 rms 1.3e-2 now names its window (80 <= a <= 140) and
interpolation in the README; verifier_c18 got 1.38e-2 with its own interpolation.
Decision of the helper not to run 128^3 at 8 per cell: accepted, not overruled [JUDGEMENT]:
after crossing the particle effect (1.4e-4) is a hundredth of the mesh difference (1.3e-2),
so the run would not change the conclusion; particle convergence at 128^3 is a G2 item.
Failed predictions on record (first_source/JOURNAL.md): P11(c') K2 A-ratio at 32^3, the
(1 + eps^2) test at a = 20, P14(c) at a = 10, P16'(i) and (ii) at a = 12, P16'(iv).
Open (G2): whether the extra grid-scale TT the wave adds by a = 12 is leakage of a
wave-modulated noise field or a response.

## stage/G1/verifier_c18 (item C18)

Confirmed: its summary reruns byte for byte from its committed results (L7); 116 numbers,
103 within 1 per cent, 113 within 5 per cent (figure a3_summary.png looked at; not in
figstyle, a style defect only); its line-125 statement is in p3_slicing.json as written.
It meets the brief of the package for the rows it took: the second-round table, gauge rows
116-117 (eps = 0.1, 0.3) and 120-123, line 125, line 101, wave-1 lines 26-27, round 3.
What the track does with each of its items:

| Item | Verifier's finding | Track's action |
|---|---|---|
| Line 125 | CONFIRMED in digits; 5.48e-5 is the initial slice (evolved 3.8e-3 to 0.0408) | note v3 rewords (owed; OPEN item 2) |
| Line 101 | 0.00857, 0.00821 hold over the 22 double-precision dumps; 0.00882 over all dumps | note v3 (already owed from verifier3) |
| Line 197 | CONFIRMED at about 1e-12 (second digit is rounding) | note v3 quotes "about 1e-12" |
| Lines 201-203, 206 | confirmed in substance with a growing-mode-only prediction (5 per cent ratios, 7 per cent phases) | accepted for G1 [JUDGEMENT]; a re-implementation with the decaying parts is not required |
| P13 rms | 1.38e-2 against 1.30e-2 (window and interpolation not stated) | README fixed (this session) |
| Line 124 (magnetic Weyl across gauges) | NOT RECOMPUTED | owed: verifier_c18b |
| Line 199 (residuals of the jittered data) | read from id.json, not recomputed | owed: verifier_c18b |
| Line 217 (second-reading bookkeeping) | NOT RECOMPUTED | owed: verifier_c18b |
| Wave-1 lines 34-36, 49-63, 70-71 (junk TT, omega_vir, cost; pancake; homogeneous; quadrature, second-order lapse) | NOT RECOMPUTED (line 34's slope -0.997 was confirmed by the G0 verifier) | owed: verifier_c18b |
| Round-3 P16' per-shell, (iv), (v); 32^3 without wave; P11, P14 at 32^3 | NOT CHECKED | lead's L6 shows reproducibility only; verifier_c18b takes P16'(v) and the per-shell fractions |
| Limit of independence: the track's definitions were read | recorded | accepted; reader, projection, reference and gauge piece are its own |
| Wrote VERIFIER-C18.md outside its directory | the package brief named that path | accepted |

Verdict on C18: met in part. Every row that carries a G1 criterion, the gauge rows and the
second-round table are now recomputed by an agent that did not produce them (G0 verifier,
verifier2, verifier3, verifier_c18); not yet recomputed: ledger lines 34-36 (in part), 49-63,
70-71, 124, 199 (residuals), 217. Owed: one more fresh verifier package (verifier_c18b,
processors only, artefacts only) or a ruling that these wave-1 scouting rows may be carried
to G2 (request to orch, this session).

## Batch 5 (2026-11-21, lead): verifier_c18b

Package `stage/G1/verifier_c18b/` (report `stage/G1/VERIFIER-C18b.md`), the second verifier of
item C18: ledger lines 34-36, 49-63, 70-71, 124, 199, 217 recomputed from the registered
outputs, processors only.

Checked by the lead from the artefacts (run B-20261121-203426-ea1e945,
`review_wave3/scripts/lb5_line59.py`, own reader of the cstat histories; figure
`lb5_line59.png` and the verifier's `pancake_c18b.png` looked at):
- CONFIRMED: line 59 as the verifier says. Largest Hr_mean over all records with
  22 <= a <= 42: 0.00751 (a = 22.56) and 0.00254 (a = 23.31); at the records nearest the five
  dumps: 0.00706 and 0.00203, the printed values. The printed numbers are right, the wording
  ("a = 22-42") was not.
- CONFIRMED: line 56 at the record nearest a = 10 (a = 9.962): 1.576e-4 and 3.216e-5; at
  a = 10.00 interpolated 1.641e-4 and 3.607e-5 (4 and 12 per cent higher), finding 3b.
- CONFIRMED: the verifier's pancake.py and small_rows.py, rerun from the registered outputs,
  reproduce its JSON files byte for byte.
- Not rechecked by the lead: lines 124, 199, 217 (finding 3e, 3f, 3g) beyond reading them;
  they do not change a printed value.

Verdicts and what the track does:
| Item | Verifier | Lead | Action |
|---|---|---|---|
| Line 59 | NOT CONFIRMED as worded | confirmed | reworded "at the five dumps after crossing (a = 22, 25, 30, 35, 41.9)" (ledger runs B-20261121-202548-3c3de2f, -203254-928275f) |
| Line 34 | CONFIRMED (1 per cent; grid ends) | accepted | reworded: ends of the 60-point grid (delta = 0.00255, 0.0495) |
| Line 56 | CONFIRMED (records nearest a) | confirmed | reworded: records nearest a = 10, 15 (a = 9.96, 15.02) |
| Line 63 | CONFIRMED; history file not in the run's inputs | accepted | the row names `runs/cosmo/dtexp_test/lim/flrw.cstat.hst` with its sha256 (ed6353a8ec0d794a...) |
| 3f Nyquist-plane momentum residual | finding | accepted, open | what AthenaK's differences do with it is not checked; recorded in OPEN.md (not a G1 item) |
| 3h exact-sheet crossing 21.029 | failed sub-prediction of the verifier | accepted | printed "21" unaffected |

With this and the v3 corrections of verifier3 and verifier_c18 (rows 101, 118, 125, 168, 197,
the (1 + eps^2) sentence with a new ledger row; run B-20261121-202758-544416e), item C18 is
PASS and nothing owed by the gate remains (stage/G1/OPEN.md).


## Batch 10a (2026-11-22, lead): card runs after 2026-11-21

No helper ran in this batch; the lead read the runs itself, from the registered outputs, with
figures looked at.

- flrw_conv J3 (B-20261121-202335-3e6a898, 128 cells to a = 1000, 2.00 card-h): confirmed from
  the output with the package's own analysis rerun (B-20261123-015452-18d2956); the 16-64 rows
  repeat the batch-6 analysis digit for digit. Outcome: G2 criterion (a) met at 16-128 cells;
  the entry-4 prediction "|e_D| at 128 at most a quarter of 64" fails (1.83e-6 against
  1.37e-6), floor attributed to the start step from 32-cell runs, J4 queued to test it at 128.
  Not confirmed: the cause of Hr growing about as N^2 with the mesh.
- shear series 1 (B-20261121-202830-417af0c): summary written and run by the lead
  (B-20261123-015919-dec4392). Confirmed: P5, P6, P11, P7 for S1, S2, S4, M1 and L1 inside the
  paper's bounds. Wrong against prediction: P4 Hamiltonian order (8.5, 14.3), S3 order, M2 sign,
  P12 convergence at small HL. Not judged: L2 (analysis NaN), P10 (guard stop).
- population: no GR run had been submitted. Cause found in the queue (silent wait on the 0.028
  data's outer tolerance, card entries in file order); corrected, pop_s014_gr on the cards.
  Defect of the sequencer (no log line while an entry waits) corrected in cards/sequencer.py.

## Batch 11 (2026-11-24, lead): runs read after batch 10a

No helper ran in this batch; the lead read every run from its registered outputs, with figures
looked at, against predictions written before the runs (journals named below).

- Sequencer: ended by itself on 2026-11-23 06:55 ("queue empty and every run closed"), after
  closing pop_s014_gr, the 0.028 re-solve, J4 and pop_s028_gr. It did not stall; it had nothing
  left. Restarted in this session with the new queue (below).
- flrw_conv J4 (B-20261123-015905-7a30278; analysis B-20261124-125457-79ce723, `analyze_step.py
  --set n128`, figure `flrw_conv/figs/fig_step128.png`): J4a, J4b, J4c hold. Confirmed: the
  amplitude floor at 128 cells is the start error of the step (0.001 - 0.002 = 1.19e-6, second
  order, 0.29 of the 0.002 error at 0.001), now tested at 128 cells and not only by analogy with
  32. Not confirmed: nothing. Figure defect: one tick label on the log axis of panel 3.
- population, re-solve of the 0.028 data (B-20261123-014850-7b7d986): R1, R2, R3 hold (first 18
  outer iterations identical; 9.1e-10 at outer 33; 67 min).
- shear, P10 (B-20261124-131336-bc61eee on a copy of series 1's S1_n64_lap1): holds, -8.7e-5
  against the 1e-4 bar; the f = 1 run carries the larger error (six times the f = 1/3 error at
  that mesh). Not confirmed: the k_x, k_z drift of 3.6e-3 over the stored track (it includes the
  blow-up after t = 0.54; not restricted).
- shear, L2: the cause of "no number" found from series 1's outputs (A rays had not reached x = L
  by tlim = 6; the four-ray window was built from two crossings). Fixed in `analyze_rays.py`;
  series 2 reruns L2 with tlim = 10.
- population, full GR (B-20261123-014847-f295ab4, -035002-bcc82bd; analysis -131918-e71996f,
  -133150-e9ef701; mosaic -133709-85c4be7): confirmed against fidL8 and the design (H1, H2, A1 to
  a = 30, Z); wrong against prediction: A1 from a = 36, A2 above 0.9 only to a = 72, the strain-rms
  half of A3, G1's cost (0.19 below 0.2), G1 for 0.028 (stop at a = 30.7). Not confirmed: what the
  high-k TT energy after halo formation is. Two analysis attempts failed on my own script (a
  dump written at the guard stop; a keyword clash in the figure step), both on record.
- shear series 2 and 3 (B-20261124-133702-4a06a52, -134209-4584052, summary -134720-c753aff):
  L2 = -0.828, -0.830, -0.835, near CosmoGRaPH and not converging (P9''b, P9 fail); S3 floor
  2-3e-5. The series-2 fan was too coarse (my design error, recorded).
- Follow-ups queued (predictions first): Newtonian reference at 128^3 (Slurm 5167), restarts
  X0-X3 of the 0.028 run (Slurm 5169), and through the sequencer the Newtonian analysis and the
  particle and mesh legs of the 0.014 GR box.
- shear L2 observer (B-20261124-135244-17ebf5c): the L2 field has relative constraint means of
  0.1-0.4 from a = 2.25 on at every N_y; the L2 values are not a converged statement. Schematic
  of the verification ladder (C10) drawn (B-20261124-135151-8e1ac95) and looked at; TT spectra of
  the GR box (B-20261124-134953-18618df): the excess starts at |k| = 4-5 k_f.
- shear series 4 and 5 (B-20261124-135516-34befaf, -135951-237e27b; summary -140808-e6ba5c3):
  the step does not move L2 (8e-5); particles along y do (1-8 per cell at N_y = 64: -0.830 to
  -0.821, converging near -0.820, beside CosmoGRaPH); N_y = 128 at 4 per cell -0.831. Wrong against
  prediction: series 4's 'Delta moves less than 2.1e-3' with 4 per cell, series 5's 'N_y = 128 within
  5e-3'.

## Batch 11b (2026-11-24 09:23-, resumed lead session): what ran after the cut of 07:20

No helper ran. The session before was stopped by the pause flag (sequencer log: flag present
from 07:20 to 09:20) with shear series 6 ended but not closed and the two stage verify results
uncommitted.

- stage verify G1 (`stage/G1/VERIFY_RESULTS.md`, 14:57Z, export of 2116dce): PASS, 0 failed
  checks, 11 of 11 scripts rerun, 22 regenerated files equal. Committed. G1 is signed already
  (coord/GATES.md); this is the formal rerun after the chains ended.
- stage verify G2 (same time): FAIL on one check only, 'runs': four runs open (card jobs 5167 and
  5169 held by the priority partition; the two initial-data solves still running). Everything
  else PASS. Not a defect of the package; rerun when those runs are closed.
- shear series 6 (B-20261124-140856-911ded9; closed by me with `nrpic-run finish`, exit 0, 27
  min on one core): reran the summary from the registered rays.json files of series 3-6
  (B-20261124-172623-03699f5, then -172643-d1e88c7 after a colour fix; `fig_ppc.png` looked at,
  both panels). Confirmed: Delta(256, 4 per cell) = -0.83915; mesh differences 9.4e-3 and 7.9e-3.
  The prediction (committed in 911ded99, before the run) holds as written but only just; the
  ratio 0.84 means no useful mesh convergence, away from CosmoGRaPH. SPEC section 7 item 5 ("within
  max(3 x own numerical error, 0.01) of -0.8183") is formally met if the own error is the last
  difference (0.0209 < 0.0237), but that error estimate is not reliable at order 0.25: judged not
  informative, L2 reported as not converged in this code.
- Defect found and fixed: `fig_ppc` drew the CosmoGRaPH line in the colour of a data series
  (fixed: grey). Defect noted, not fixed: the shear journal headings of 07:00-07:35 carry clock
  times about 1.5 h later than the registrations of the runs they predict (06:08 PST for series 6);
  the order (prediction committed before registration) is established by git, not by the headings.
- Initial-data solves for the particle and mesh legs (B-20261124-135029-3fe13f6,
  -135030-b54972f): running since 05:50, at outer iterations 16 and 13 after 3.6 h (13-16 min per
  outer iteration; the change of psi falls exactly as in the 128^3 one-per-cell solve). Not judged
  yet; the time part of I3 (256^3 in 3-8 h) will likely fail (about 9 h expected from the rate).
- Changed in the queue: the 256^3 GR leg writes restart files every 1.0 in t (decision 0032 item 2);
  the Newtonian reference moved from the held card job 5167 to two processor runs
  (B-20261124-172958-fc4a2cf, -73b0662, prediction N1p in population/JOURNAL 09:29).
- Newtonian reference on processors: 33 s per step on one core (about 13 h per run); the time part
  of N1p fails; card job 5167 cancelled before it ran (manifest 'failed, exit 1': it never started).

## Batch 17 (2026-11-25 03:46-, lead): the three population runs that ended in the shared queue

Checked from the artefacts (run directories, guard files, histories, analysis JSON, figures looked
at), each against the prediction committed before its registration (git: X0-X3 in cb0bb7d9f,
GD1-GD3 in 614abe3be, Q1-Q2 in 6d2c3b7b1, 05:35-05:50 PST on 2026-11-24; registrations 13:04 PST
and later). `nrpic-run finish` of the three runs hashes 45-62 GB each; the analyses were started
while it ran (read only) and the order is on record in the analysis manifests' purposes.

- q0005, X0-X3 (B-20261124-210432-6c4d005; analysis B-20261125-115619-ad8b3f4,
  `population/figs/pop_stop028.png`). Confirmed from `pop.guard.txt` of each case and the base:
  X0 stops at the base's time and cycle (9.086462674958188, 599), its history rows equal the base's
  to every printed digit; X1 stops at 9.07865; X2 reaches t = 10 with exit 0 and K < 0 everywhere
  from t = 8.48. X3 never started: `dt_lightspeed` is not in the restart's stored input and the
  command line may not add it. Wrong in the batch-11 design: X3 could not run as specified (setup
  error of that lead, on record; not retried, X2 answers the question). Not confirmed: whether the
  shifted 0.028 box lasts to a = 143 (q0044).
- q0004, gauge leg (B-20261124-210431-6bf48af; analysis -115558-2ab4161, comparison
  -120818-1dfae55, `population/figs/pop_legs.png`). Confirmed: t = 21.916 at cycle 1421, exit 0, no
  guard file, 11.1 min of card time. GD1 holds (time part fails: 0.185 against 0.2-0.5 card-h),
  GD2 holds for counts and fails for the largest masses (+10 to +16 per cent), GD3 holds in both
  parts (high-k Omega 950 times smaller at a = 121). The band ratio of GD3 rests on the per-shell
  Omega spectrum divided by the shell's squared wavenumber, an approximation inside each shell
  that is common to both runs (`compare_legs.py` header); the exact mode sums are in the JSON as
  rms_raw, rms_cor over all k only.
- q0006, particle leg (B-20261124-223926-33194d9). Confirmed from chain/events.log: two segments
  cut by SIGTERM at 15:42 and 17:08 PST, the chain ended FAILED at its cap of two segments
  (the v0.6 chain script counts a signalled attempt), last row t = 17.477 (a = 94.8), newest
  restart rst/pop.00008.rst (t = 16.0). Closed as failed; the continuation is a new run (q0042).
  Analysis to a = 94.8: B-20261125-115657-91b61ec (see the next paragraph when it ends).
- Initial-data solves of the legs (B-20261124-135029-3fe13f6, -135030-b54972f), prediction I3 not
  judged before: HOLDS (outer change 8.3e-10 and 8.4e-10, Hamiltonian residual 2.1e-11 and
  3.2e-11, both below 1e-7 and 1e-9; the 256^3 solve took 6.1 h, inside 3-8 h). Wrong in the
  previous HANDOFF: "the time part of I3 likely fails" (it holds).
- Defects of this session: a log of a background `nrpic-run finish` was written to
  `scratch/B-emd-gw/tmp_finish_p8.log` instead of `scratch/B-emd-gw/tmp/`; one `finish` was cut
  by a 110 s timeout before it wrote anything (manifest unchanged, rerun in the background).
- Particle leg analysis (B-20261125-115657-91b61ec, comparison -121830-9ecb59c): judged in
  population/JOURNAL 04:20 (Q1 part 2 fails, Q2 counts hold, mass at a = 64 fails); the particle
  leg's finish ended with status failed (exit 1, the chain's cap), 127 files checksummed.
- Stage verify G2 without checksums (export of 37439b2, 12:10Z): every check PASS but 'runs': seven
  runs not yet closed at the export (five finishes still hashing, the mesh leg in Slurm, one
  analysis running). Not a defect of the package; the full verify with checksums waits for q0007,
  q0042, q0044 and the five finishes. G2 is not complete (stage/G2/OPEN.md); not listed for review.

## Batch 21 (2026-11-25 08:56-09:30 PST, lead, processors only)

Package reviewed: population, the Newtonian reference at the GR runs' own particles (processor
runs B-20261124-172958-fc4a2cf, -73b0662; analysis B-20261125-122434-060d53d, started by the lead
of batch 17 and left running). Checked from the artefacts: the analysis ended with exit 0 at
12:49Z (`.nrpic/result.json`), closed with `nrpic-run finish` (8 files hashed); its copies in the
package (`results/analysis_n128.json`, three figures) were uncommitted and are now committed. The
lead reran the comparison against both GR gauges (B-20261125-165836-70b17b6, -165845-0621554),
recomputed every N2-N4 number from their JSON, looked at both figures, and tested the N4 failure
in three further registered runs (band test, same particles through one estimator, radiated part).
Predictions were written before each run (population/JOURNAL 2026-11-25 08:58, 09:00, 09:03,
09:05, 09:24).

- Confirmed: N2 in both gauges (counts in band at every catalogue; at a = 121 ten of ten matched,
  median |dM| 2.5 and 2.8 per cent); N3 (Newtonian amplitude scaling, counts in band, largest mass
  within 4 per cent at a = 25-60); the GR and Newtonian particles move alike (velocities within
  0.3-0.6 per cent, positions within 0.002-0.08 cells to a = 36, B-20261125-170535-84c9ba5).
- Wrong in the package, found here: `analyze_gr.py` `hqs_particles` deposits the GR particle file's
  rest-mass weight (m W psi^6 ..., `make_ic.py` line 133; spread 2.8 per cent) as mass. Its
  quasi-static estimate is high by 11.6 times at a = 2.3 and 1.14 at a = 36; with equal masses the
  GR and Newtonian particles agree within 6 per cent. Every earlier use of `Omega_qs_part`,
  `spec_qs`, `cmp_*_qs` (A1-A3 of 2026-11-24, GD3's "particles' estimate" and the ratio "5.4e-7
  against 8.3e-7 at a = 121") is not a reference until rerun. Large defect: listed (OPEN.md C9),
  not fixed here (an hour of processors with a prediction first).
- Wrong in the batch-17 review and CHECKLIST C9: "the two gauges bracket the Newtonian mass"
  (against fidL8, other particles). With the same particles the zero-shift masses are the closer
  ones (largest halo -2 to -5 per cent, Gamma driver +7 to +11). Withdrawn in C9 and in the note.
- Failed predictions of this session: N4 as written in both parts (quasi-static: cause found;
  radiated: 0.29 against a factor 2, cause not tested), GN1 (gauge order of the masses), GN2 after
  a = 36, NB1 (the excess is not the grid), VC1 second part, VC2 side statements. One defective
  analysis on record (B-20261125-170051-49ada01, unlike units; rerun -170116-0b635a0).
- Not confirmed: why the radiated measure does not follow the sigma^(7/2) map between the two
  Newtonian boxes; the gauge dependence of FoF masses by a proper-distance mass.

G2 products without a card, this session: one data figure and two schematics for the note
(B-20261125-171148-563a6f0, looked at; C16 PASS), the G2 section of the note with ledger Table VIII
(checker with --compile clean on the new text, pages read), the reproducibility list
`stage/G2/REPRODUCE.md` (C6 PASS), the ladder schematic's SVG committed from its run. C15 stays
open (package scripts that draw several figures). Stage verify without checksums: every check
PASS except 'runs' (q0007's chain B-20261125-093500-242d3a3 is in flight).

Queue entries waiting for a card, nothing partial read: q0007 (job 5283 pending), q0042, q0044.

## Batch 23 (2026-11-25 18:17-19:15 PST, lead): q0007, q0042, q0044 ended; equal particle masses

No helper package this session; the three queue entries were checked from their outputs, each
judged against the prediction written before it ran (population/JOURNAL 2026-11-24 06:10,
2026-11-25 04:00), with registered analyses and figures looked at.

Confirmed from the artefacts:
- q0007 (mesh leg, 256^3, zero shift, B-20261125-093500-242d3a3, closed as failed, 3.23 card-h
  over seven jobs): `pop.guard.txt` gives the non-finite stop at t = 18.2109 (a = 102); the
  history (B-20261126-024849-87e72b7) shows K_max > 0 from a = 79.9, which neither 128^3 run has.
  M1 refuted; M4 not judgeable at a = 141, fails at a = 36-100 (Hr ratio 1.11-1.36 against 2).
- q0042 (P8C, B-20261125-221742-5100a22, 0.22 card-h): exit 0 at the time limit; continuation
  repeats the cut run to 4.2e-12 (P8C1, P8C2 hold); Q1 constraint part holds (2.93 at a = 141).
- q0044 (S28GD, B-20261126-011415-449c8ce, 0.13 card-h): exit 0 at the time limit, no guard,
  Hr_mean 1.1e-2 at the end (S1 holds).
- R25 applied to halo masses: the GR files' rest-mass weight made halo masses about 5 per cent
  heavier (equal-mass catalogues B-20261126-022407-87e8803 against B-20261125-115558-2ab4161).
  With equal masses N2e and GN1e hold (B-20261126-024936-1ee0a16, -024941-647553b): batch 21's
  "zero shift is the closer gauge" is reversed, and the note (section VI, fig_pop_gauge (b),
  ledger) now says so (B-20261126-025137-7686b91).

Wrong or defective, and what the track does:
- Batch 21's GN1 judgement and its note text used weighted masses: withdrawn on record, redone.
- S2/S3 (batch 17) wrote a' = 4a for "the same stage"; the stage is sigma1 a, so a' = 2a. Judged
  at the same stage; the written pairing reported beside it (judge_s028gd.py).
- The two journal headers "18:35" and "18:50" of this session were not read from the clock
  (corrected in the 18:30 entry; labels kept because manifests cite them).
- analyze_gr.py assumed one dump per 0.25 in t from the file index; the 256^3 chain wrote every
  0.5 with extra dumps at segment ends. Fixed (header time) before any 256^3 analysis.

Not confirmed (running at the end of the session, registered, to be closed and read next):
M2, M3 (B-20261126-022356-52c2460, 256^3 strain and halos to a = 100), Q1 high-k part
(B-20261126-022838-27fab1b), S2, S3 (B-20261126-022403-82f6e69, then `judge_s028gd.py`).

Decision: the gauge at a second mesh is needed (the zero shift fails at 256^3 and the track reads
its strain in the shifted gauge); queued as q0060 (`pop_s014_gr256_gd`, priority 2, v0.7 card
executable and chain, ceiling 6 card-h), predictions GM1-GM4 written before.

## Batch 28 (2026-11-26 13:20- PST, lead): q0060 and the three detached analyses ended

Checked from the artefacts (registered outputs, figures looked at), not from earlier summaries:
- q0060 (B-20261126-105021-6343c13): chain DONE (tlim) at t = 21.916 after five jobs, no guard
  file; closed with `nrpic-run finish` (261 GB hashed in the background). GM1 holds and GM4 is
  refuted, both from its history (B-20261126-212502-e9e4f4e, pop_leg_histories.png).
- B-20261126-022356-52c2460 (256^3 zero shift, equal masses), -022403-82f6e69 (shifted 0.028
  box), -022838-27fab1b (8 per cell joined): exit 0, closed, read through `compare_legs.py
  --halo-base` (B-20261126-212541-b647c59; the option added this session so the halos compare
  with equal masses while the strain base keeps its metric strain) and `judge_s028gd.py`
  (B-20261126-212604-a508e94). M2 counts hold, masses fail at a = 64-72; M3 holds to a = 50, fails
  just at a = 100 (1.214), its high-k part holds (4-23 times with the mesh); Q1 high-k part
  refuted (ratio 0.98-1.01); S2, S3 hold at the same stage. Every number in population/JOURNAL
  2026-11-26 13:27 was read from these JSON files in this session.
- C15: the four multi-figure analysis scripts split into one script per figure; the fifteen
  figures equal the earlier drawings pixel for pixel (B-20261126-213450-f833a78).

Wrong or defective, and what the track does:
- GM4 (written by the batch-23 lead) expected truncation error to dominate the mean Hamiltonian
  constraint in the shifted gauge; it does not (ratio 1.11). On record; C3 judged FAIL as written;
  ruling requested (outbox 20261126T213945Z g2-rulings-l2-and-constraints).
- pop_gr_halos and pop_gr_stop as drawn in batch 11 (B-20261124-133150-e9ef701) differ from what
  the current analyze_gr.py draws from the same JSON (changes since batch 11; the halo panel of
  batch 11 used weighted masses, R25). The G2 package now cites the batch-28 drawings.
- Cosmetic: pop_s028gd.png tick labels overlap; pop_gr_constraints.png y labels cut.
- The note's G2 schematics named the legs as queued: refreshed (B-20261126-215051-2a5e90d).

Not confirmed (running at the end of the session): GM2, GM3 (analysis B-20261126-212212-c54d979,
registered, 5 workers).

## Batch 34 (2026-11-27 15:21-15:45 PST, lead)

No helper ran in batch 34; the lead closed the two processor runs batch 29 left running, ran the
C3 card member, and rechecked batch 29's series-7 judgement from its outputs.

- Series 7 (C1; runs B-20261126-222544-f3a5176 and judge B-20261126-230056-294b265, batch 29):
  CONFIRMED from `series7.json` with a separate computation: differences 5.145e-5 and 2.062e-5,
  ratio 0.4007, order 1.319, Richardson 0.0538344, finest minus extrapolated -1.38e-5; constraint
  means Hr 3.62e-6, 2.73e-6, 2.55e-6 and Mr 2.33e-4, 1.66e-4, 1.64e-4 (journal values hold).
  `series7.png` looked at: crossing at t = 8.8-9.0 in panel (c), after t_A = 4.12; the constraint
  means climb three decades from t = 6-7 toward the crossing. Cosmetic: the Richardson marker of
  panel (a) sits on the axis. Not confirmed by this lead: the crossing measure itself (smallest
  neighbour spacing along y per column) was not recomputed from the snapshots; left to the verifier.
- C3 step 1 (B-20261126-222552-2e44186): CONFIRMED against the 128^3 data's meta.json (146 modes,
  sigma1 equal to 1e-16, H residual 1.2e-12); the step-1 wall time (61 min) is outside 30-60 min.
- GM2/GM3 (B-20261127-232236-7ab7aa2) and C3 (B-20261127-232628-1361e3b): this session's own runs;
  predictions were written before (population/JOURNAL 2026-11-25 18:50 and 2026-11-26 14:25);
  outcomes in population/JOURNAL 2026-11-27 15:24 and 15:28; figures looked at. An independent
  check needs the fresh verifier (C18); OPEN.md says what it should recompute first.
- Note v4 (B-20261127-232833-5891f77): prediction for the rebuild held (PNGs byte-equal, one new
  table); checker and compile clean apart from earlier sections' candidates.

## Batch 37 (2026-11-27 18:56-19:40 PST, lead): the fresh G2 verifier; the 256^3 member at eight per cell

Package reviewed: the G2 verifier of batch 35 (stage/G2/verifier/: VERIFIER.md, JOURNAL.md,
scripts, figs; runs B-20261128-021054-577fc9d to -022420-5d1f804). Its report is copied to
stage/G2/VERIFIER.md. Checked from the artefacts, not its conclusions:
- Confirmed: its figures v2_strain, v5_halos, v3_constraints, v4_shear_crossing read against the
  claims; its high-k numbers from its run file v7_highk.json (1864.09 with the files' shell cut,
  1699.86 with every mode off the Nyquist planes, corner share 0.0896 of the shifted run's measure),
  now ledger row g2_hikcut; its constraint extremes recomputed by my own pairing script
  (pair_ratio.py, B-20261128-030556-5ef9294): interpolated pairings give 1.405 and 1.405, its 1.39-1.41.
- Its predictions that failed (V3, V5, V7b) are on record in its journal; none was recorded as held.
- What the verifier did not cover is stated in its section "Coverage": C18 PASS with that limit.

Answers to its findings (section 5):
- (a) momentum ratio "from a ~ 36": WRONG in the note; corrected (1.45-1.99 for 36 <= a < 49, 1.71-2.16
  from a = 49; pair_ratio run). Note v5 (run_all B-20261128-030805-78634c0).
- (b) one-per-cell zero-shift Hamiltonian extremes: NOT REPRODUCED by the verifier, now explained:
  Table VIII's 1.05-1.37 is the ratio at the catalogue epochs (judge_c3.py; reproduced by pairing E);
  Table VII's 1.11-1.36 is six epochs with another interpolation (not reproduced by E: 1.13-1.37);
  every record gives up to 1.41. Rows renamed, new row g2_pair; the conclusion stands.
- (c) the high-k ratio "about 950": depends on the shell cut by about ten per cent; said in the note
  text and in ledger rows g2_hik, g2_hikcut.
- (d) L2's crossing before the rays: NOT CHECKABLE (no snapshot after t = 0); now worded as an
  inference in the note (abstract item xiii, section VI), with the Zel'dovich estimate's record for
  series 7 (10.7-14.9 against 9.0-9.25 seen: not conservative). No run can now add the snapshots
  except a rerun of L2 with snapshots (not done; L2 stays FAILED, its cause inferred).
- (e) SPEC item 5 should ask for convergence first: agreed; dated amendment in shear/SPEC.md section 7;
  no verdict changes.
- C2: the gauge leg is recorded as an identified dependence on the gauge (20 per cent in the band
  strain at a = 100), not a convergence; the halo catalogue at one particle per cell as FAILED in the
  mesh (decision 0049 item 1).

The member 256^3 at eight particles per cell (decision 0048 item 3): it fits one card. Registered fit
B-20261128-030350-19295a4 (mem_fit.png looked at): 42-46 GiB by two linear models of the logged peaks
of q0070, q0006 and q0060, 76 GiB as a bound, on an 80 GiB A100 (E1 holds). Card time 12.2 card-h
(8.0-16.4), against 4-7 expected (E2 refuted; the first fit run B-20261128-030214-20f2961 got 4.35
from a wrong division and is superseded). Initial data started detached, one core
(B-20261128-030420-33ccdca, run_gr_ic.sh 256 8 --ppc 2, expected 30-55 h); predictions I1-I4, K1-K3
in population/JOURNAL 2026-11-27 19:02. Queue entry (priority 2, release build, chain, q0060's deck
with the new files) by the session that checks the data. Its same-gauge partner at 128^3 (eight per
cell, Gamma driver) is asked of the orchestrator.

Stage: the full checksum pass of batch 34's commit (PASS, 0 failed checks, 13883 files, 1166.91 GB)
is committed (397511402) and kept in scratch/B-emd-gw/tmp/VERIFY_RESULTS_full_631acef.*; collect,
verify and report rerun on this batch's commit.

## Batch 39 (2026-11-27 19:31-20:45 PST, lead): G2 HELD (decision 0050); the two conditions of item 2; the review's corrections

State recorded without softening: gate G2 is HELD, not signed (coord/GATES.md; decision 0050;
stage/G2/GATE_REVIEW.md). The convergence item C2 is met for the band strain only up to a = 49;
after that the two gauges differ by 5, 20 and 36 per cent at a = 64, 100, 132 (reviewer's run
B-20261128-032405-7c4aa64), and the particle-number leg existed only with zero shift. C2 now
reads FAIL in CHECKLIST.md, with the a <= 49 part stated as met.

Condition (b), particle number in the Gamma-driver gauge: q0107 (label pop_s014_gr_p8_gd; run
B-20261128-034731-640f4f4; Slurm job 5585, pending on priority at the end of the session; release
build core-v0.8; about 0.85 card-h). Predictions G8a-G8c written first (population/JOURNAL
2026-11-27 19:36). Not judged: the job had not started.

Condition (a), a gauge-invariant measure from the dumps that exist (predictions W0-W5 in
population/JOURNAL, each written before its run; outcomes there):
- Reader tested on an analytic field first (B-20261128-034232-f589717): the proper-volume magnetic
  Weyl invariant I_B of a plane TT wave is exact to 1e-4 at 64^3 and moves by at most 2e-5 under
  three families of finite coordinate maps. Failed prediction on record: W0's claim that the maps
  would move the TT band by more than 10 per cent (they moved it by 2e-4 to 4e-2; my reasoning that
  (d xi)^2 carries a TT part was wrong for these maps; a probe with A = 0, unregistered, gave 1e-32).
- Same slices (W1 HOLDS): proper volume, <K>_V, <alpha>_V agree to 3e-4 or better at a = 49-132.
- The invariant (B-20261128-040834-8e1587d; figure population/figs/weyl_gauge.png,
  B-20261128-041012-0e5b3f2, looked at): I_B ratio 0.902, 0.913, 0.837, 0.841 at a = 49, 64, 100,
  132 (W2's 5 per cent FAILS); median 0.998, 0.985, 0.936, 0.821 and larger-lapse half 0.996,
  0.986, 0.957, 0.883 (W4 REFUTED: the gauges differ where both resolve the field). In amplitude
  (square roots) the invariant differs far less than the band strain (median 0.97 and 0.91 against
  0.80 and 0.64 at a = 100, 132): most of the band strain's gauge dependence is coordinate, but the
  computed fields themselves differ by a few to 9 per cent late. **Condition (a) is not met by
  this measure.** Two candidate causes, both untested: truncation that differs between the
  coordinate systems, and the constraint violation (mean relative momentum constraint 0.18-0.20
  late at one particle per cell in both gauges). Under way: W5, the mesh scale of the same
  statistics (256^3 Gamma driver; background run B-20261128-040950-1404d91, about an hour).
- Failed or stopped runs on record: B-20261128-033804-a68e9a1 (inv3), B-20261128-033853-e516942
  and B-20261128-034914-1e7a68f (data runs stopped by hand: row keys; then too slow with the band
  reader and three 256^3 dumps together; the second's rows at a = 25-81 are kept).

Corrections the gate review listed (section 6), all made: C2 evidence and note Sec. VI F and summary
say the particle-number leg is zero shift; the gauge dependence quoted as a function of a (ledger row
g2_gauge_a from the reviewer's run); main.tex's stream-crossing sentence replaced (the reference codes
at H L = 4 are particle codes, draft.tex:360, read this session): the cause of the shearing-dust L2
failure is open again; note Section VII rewritten for G2; the ladder schematic's stale rungs (run
B-20261128-035439-399549b, looked at); EVIDENCE.md title and batch 37-39 runs; REPRODUCE.md rows;
the pancake row under C1. Note v6: run_all B-20261128-035351-296cf80, compiled, checker without
undefined references or overfull boxes, page 16 read. Scope: two dated amendments (2026-11-27) in
scope/SCOPE.md section 6 (decision 0050 item 3).

## Batch 40 (2026-11-27 23:26 PST on, lead): condition (b) closed in part; W5 void; C2 over the whole range

No helper packages this batch; the items are the lead's own readings, checked from the artefacts.

- q0107 (B-20261128-034731-640f4f4): CONFIRMED complete from chain/events.log (segments 1 and 2
  cut by SIGTERM after 1371 s and 796 s, each continued from its restart file; segment 3 ended at
  tlim, t = 21.916) and from sacct (5585, 5594 PREEMPTED, 5603 COMPLETED). Closed with nrpic-run
  finish (164 files). G8c holds (0.774 card-h), G8b guard part holds.
- W5 (B-20261128-040950-1404d91, batch 39): WRONG. Its rows file records the header time of each
  dump: the 256^3 rows are t = 12, 15, 18, not 14, 18, 21 (the script mapped index to time; chain
  segment ends add dumps). Every M_* ratio of that run is void; nothing was concluded from it in
  batch 39 (W5 was pending), so no statement has to be withdrawn. Fix: weyl_gauge.py splitx picks
  each dump by its header time and refuses a mismatch above 0.02 in t; rerun inside
  B-20261128-074116-363f95f (files 16, 21, 25 at t = 14, 18, 21, printed at the top of its log).
- W6, first rows (a = 49): CONFIRMED from the run log of B-20261128-074116-363f95f: I_B and its
  median at eight per cell equal those at one per cell to 1e-4 and 2e-3 in each gauge, so the
  gauge ratio at a = 49 does not move with the sampling. NOT CONFIRMED yet: a = 64-132 (running).
- G8a and its corollary: NOT JUDGED (B-20261128-074111-e2fcd72 running). What the track does: the
  next reader runs judge_g8.py on its output (HANDOFF.md gives the command and the bounds).
- C2 over the whole range (CHECKLIST.md, batch-40 paragraph): mesh in the driven gauge met to
  2.8 per cent over a = 2.3-132 (B-20261127-232236-7ab7aa2); zero-shift mesh not met after a = 50;
  particle number with zero shift met to 2e-3 (Q1, reviewer's RC1); gauge within 1.6 per cent only
  to a = 49; invariant not met. C2 stays FAIL; I recommend nothing about the signature: that is
  the second review's.

## Batch 42 (2026-11-28 10:25 PST on, lead): G2 signed; G3 scope written before production; the readings it needs first

No helper packages this batch. Gate G2 is SIGNED, pass with reservations (coord/GATES.md
2026-11-28, tag stage/B-emd-gw/G2-pass-20261128, decision 0051 item 1), on the second review.

Corrections the reviews still listed, checked against the artefacts:
- Part 1 section 6, items 1-4: made in batch 39 (this file, batch 39 section); not reopened.
- Part 2 P5: (a) the finish of B-20261128-074111-e2fcd72 was in the worktree uncommitted: COMMITTED
  (267e54b33; status failed, exit -15, no row written). (b) Both batch-40 analyses ended with exit
  -15 at 08:00:35Z although the handoff said none was to be killed: RECORDED (population JOURNAL
  2026-11-28 10:30, CHECKLIST C2). Cause [JUDGEMENT, not tested]: they were children of the batch-40
  session and ended with it; the 256^3 initial data, started with its own session id (setsid),
  survived. Long local runs are started detached from now on (L0 is). (c) G8a, its corollary and W6
  judged from the reviewer's runs, not rerun: CONFIRMED by reading GATE_REVIEW part 2 P2 against its
  run ids; recorded in population JOURNAL 10:30. (d) C2 marked PASS in CHECKLIST.md with the second
  review's reading (07990f09e). (e) main merged (c0b8e9558, release core-v0.9).
- The harness verdict of G2 stays FAIL on 'runs' only (the 256^3 initial data run by design);
  STAGE_REPORT.md regenerated. Not a reservation of the signature.

Own readings of this batch (registered, figures looked at):
- B-20261128-183000-6803658 (read_constraints.py, constraints.png): G8b's constraint part HOLDS
  (Mr 0.0595 at a = 141 at eight per cell against 0.203 at one; seen in the file tail before the
  run, so a record, not a test); C1 FAILED, not refuted (Mr ratio 8/1 per cell 0.201-0.287 at
  a = 49-132 against my band 0.25-0.45); C2 HOLDS (256^3/128^3 at one per cell 0.875-0.902):
  the constraint level follows the sampling, not the mesh.
- W5c (B-20261128-182958-99fdfb5, judged B-20261128-185702-62d5af1, judge_w5c.png looked at): (i) and
  (ii) HOLD, (iii) FAILS, not refuted. The core-weighted Weyl invariant is not resolved at 128^3
  (mesh ratio 2.19 at a = 132 in power) and is excluded from G3; the median is admitted (1.035).
  CONFIRMED from the rows: W5's two rows at valid epochs repeat exactly.
- L0 (volume lapse, 64^3 at eight per cell, processors): B-20261128-183546-b5c8d14 (two threads)
  stopped at cycle 48 by nrpic-run stop to use the freed cores; the athena child, detached, had to
  be ended by its process id (it wrote a restart file at cycle 48); B-20261128-185816-4861ad2 (five
  threads) running, read by the next session.

G3 scope: `scope/SCOPE_G3.md` (c5f09ad48 and later), written before any production run; the
first-source clause of SCOPE.md section 6 placed there (item 8, F256) with a dated pointer in
SCOPE.md; the gauge leg named as the lapse condition (volume lapse against conformal-time lapse,
item 7) with L0-L4, each able to fail. Nothing of the production set is queued; the scope asks for
an independent review first (outbox).

## Batch 45 (2026-11-29 00:46 PST on, lead): the independent review of the G3 scope checked; scope amended; step 1 queued

Package reviewed: `g3/scope_review/` (helper of batch 43; SCOPE_REVIEW.md, JOURNAL.md,
scripts/review_calc.py, run B-20261128-195432-abda58d; failed first attempt B-20261128-195349-a08d583
on record). Checked from the artefacts with readers of my own (`g3/scope_check/`, predictions
committed before each run: 09bf2f4c6, f37c59183, cd54fdfd8 and the 00:57 entry):
- B1 CONFIRMED and found WIDER than stated. The factor a is in the code (synthetic pair through the
  population reader: R_rel = -0.292893 in the files' form, 0 without a; B-20261129-085431-cd54fdf).
  The review's fix "S_n/(n^2 c_f a)" is NOT sufficient: the files' form also carries a shell weight
  q = 1.10-1.43 (rint shells, off-axis modes weighted by (|k|/n k_f)^2), different between members by up to
  10 per cent; my prediction that the form is exactly c_f a times the band power FAILED. The exact
  per-mode band changes R_rel by up to 0.047 against form/a (B-20261129-085800-8eb4cc6). The review's
  R_rel numbers without a (-0.034, +0.019, -0.010, +0.171, -0.025) reproduce exactly; in the exact
  band they are -0.003, +0.026, -0.025, +0.179, +0.023.
- B2 CONFIRMED (sharper): the review's bracket reproduces within 0.006 in the files' form; in the
  exact corrected band it is +0.006, +0.020, +0.049, +0.268, +0.577 at a = 16-66. My first reading
  of it (K3, raw band of both shifts) was wrong by my input, and is on record as such.
- B3 CONFIRMED in its linear part (own ODE and closed form agree to 7e-12; shell 1 at a = 16:
  +0.183; weighted +0.158, -0.008, -0.067, +0.012, +0.018). The reading the review could not do: the
  Newtonian pair at 128^3 holds the similarity in the band to 0.012 at a = 4-66 through the code's
  own quasi-static source (B-20261129-085401-c5c3943). `analyze.py --gw newton_s028` was started as
  asked (B-20261129-084952-09bf2f4, one core, running at the end of the session; its output is the
  box energy measure, not the band, so A3 does not wait for it). NOT CONFIRMED: B3.3 (the -21/+36
  per cent of P4') does not carry into the band of the G3 box.
- S1-S5 ACCEPTED (A4-A8); under S1's own rule the median Weyl statistic is not admitted for the shift
  comparison (mesh/gauge 0.52 > 1/3), which the review's wording left implicit. N1-N6 accepted (A9).
- Arithmetic: none of the review's numbers I recomputed was wrong.

What the track does: scope/SCOPE_G3.md section 13 (A1-A10, dated, earlier wording kept, pointers
in sections 2, 3, 5, 7, 8, 9, 10); pushed (7e3d1bf46) before any production entry; step 1 queued
(q0118-q0121, priority 2, one per cell, 0054 item 5). L0 read: HOLDS; L0b (ii) refuted
(indicative). Card-hours this session: 0 (four entries waiting, about 0.8-1.2 card-h).

## Batch 46 (2026-12-01 04:33 PST on, lead): the stranded file; step 0 on processors; M8 queued; step 1 dispatched

No helper package finished since batch 45; this section reviews the batch-45 lead's own claims
(mine) against new registered numbers, and records what the track does about each.

- The stranded file. `population/results/analysis_n128s028.json` (output of
  B-20261129-084952-09bf2f4, written into the worktree after the batch-45 commit) kept q0118-q0121 on
  "worktree not clean" for two days (decision 0057 item 4). It is the sibling of the committed
  analysis_*.json files and belongs in git: committed 04:33 (1957b7ec3), pushed; the four entries
  dispatched at 04:36 (jobs 5991-5994). Ruling 0057 item 2: the lapse leg q0121 is covered; its
  partner is gd1, B-20261124-210431-6bf48af (same particles B-20261121-211707-d795743, seed 1).
- 256^3, 8 ppc initial data (B-20261128-030420-33ccdca): CONFIRMED complete; I1-I4 hold
  (population JOURNAL 2026-12-01 04:39); M8 queued as q0127 (priority 2, chain, v0.9 card build,
  --gpu-hours 20).
- A1's reader test RE-R: CONFIRMED passing at realistic amplitude (2e-15); my first test failed as
  written (7e-12) because my synthetic fields were stored as 1 + h with tiny h (float64), a cause
  tested by a second run.
- WRONG (mine, batch 45): the constant-source linear transient "+0.158 at a = 16" (A3, K4 of
  scope_check). The per-mode wave reference from the code's own Newtonian source sequence gives
  -0.002 (B-20261201-124716-b4fcace). The batch-45 model put the whole of each shell at |k| = n k_f;
  the off-axis modes of shell 1 have other phases and the transients cancel in R_rel [JUDGEMENT on
  the cause]. What the track does: A11 withdraws the number and lifts the a = 16 embargo of A3.
- NOT CONFIRMED (mine, batch 45 and scope item 10): that a departure from the Newtonian similarity
  might appear first at a = 49-66. The GR excess +0.179 at a = 49 is reproduced by the Newtonian
  wave reference, +0.164; Delta R(49) = +0.015 with the mixed-shift members of batch 45. What the
  track does: Delta R is taken against R^{N,wave} (A11); the step-1 shift and lapse legs decide the
  gauge part; the item-10 prediction is expected to fail and is judged as written.
- WRONG in use (batch 45): R_rel at a = 25 (+0.026) paired a zero-shift 0.028 member with a
  driver 0.014 member in the raw band; the zero-shift pair gives -0.074 (B-20261201-130237-fcf6527).
  Not used (A11).
- CONFIRMED: the early GR band is second order (N6, ratio 16.4-19.5) and follows R^{N,wave} at
  a = 4-16 within 0.011 (G-early). The GR code's early TT strain is the Newtonian-sourced wave
  equation from zero data, as the scope assumed for A3.
- Step 1: S-a (q0118) closed and read (B-20261201-133735-2a562a1): it survives to a = 143 and the
  driver pair S-a/gd1 follows R^{N,wave} within 0.045 at a = 4-66 (+0.179 against +0.164 at
  a = 49). S-c and S-b closed and read (B-20261201-134455-b3b4cef): A2 first part HOLDS (eta
  difference <= 0.001 at a <= 32), second part FAILED (0.0008, 0.0017 at a = 49, 66, not >= 0.06):
  eta does not move R_rel; what the track does: no departure is claimed after a = 50 (Delta R
  +0.015, -0.045 against R^{N,wave}, A5's error terms and L4 missing); a stronger shift leg would
  vary shift_Gamma. L1' closed and read (B-20261201-135554-ff56904): L3 HOLDS (R_l within 0.0003
  at a = 100, 132), L2 FAILED, not refuted (0.968 at a = 25, 0.979 at 16).
- Card-hours this session: 0.80 (S-a, S-c, S-b, L1'); M8 8-16 queued.
- Horizon masses (0057 item 3): none in B's packages since G2 (no horizon is formed at the
  amplitudes of G3); nothing to repeat.

## Batch 49 (2026-12-01 09:15 PST on, lead): the independent check of section 13 reviewed; A12 written; step 2 queued

Reviewed: `g3/scope_check2/` (helper of batch 48b; CHECK.md, JOURNAL.md, scripts own_wave.py,
own_band.py, own_abs.py; runs B-20261201-141215-bf0765f failed in its own self-test, on record,
B-20261201-141229-a17e8db, -141359-c3ea71b, -142636-0c4d0c6). Ruling 0061 item 8. What I did:
read the three JSON outputs, compared every number CHECK.md quotes in sections 1, 4 and 5 that
rests on them, compared with my own step-1 numbers (`g3/step01/JOURNAL.md` 05:42-06:04), and
looked at the three figures (own_wave.png, own_band.png, own_abs.png). I did not rerun the
check's scripts (four processor cores were busy with step-2 data; the outputs are registered
and checksummed in each run's sha256sums.txt).

- CONFIRMED from own_wave.json: R^{N,wave} by the exact Green's function, -0.2085, +0.0126,
  -0.0022, -0.0353, -0.0041, +0.1636, +0.0504 at a = 4-66, within 0.0005 of my RK4
  (B-20261201-124716-b4fcace); the analysis-mesh change ng 128 - ng 64 = +0.0001, -0.0005,
  -0.0003, -0.0064, -0.0081, +0.0068, -0.0218 (W-c failed as written, not refuted: 0.022 at
  a = 66 is half my residual there); Delta R(eta 1, ng 64) = +0.0095, +0.0084, +0.0042, -0.0237,
  -0.0339, +0.0154, -0.0454, mine within 0.0005; on ng 128 it becomes +0.009, +0.009, +0.004,
  -0.017, -0.026, +0.009, -0.024; half-mode jackknife std 0.060, 0.052, 0.034, 0.011, 0.023, 0.026,
  0.068 (the check's "0.011-0.068").
- CONFIRMED from the figures: own_band.png shows the eta difference flat at zero, the shell-weight
  ratio q swinging +0.10/-0.09 (why A1 withdrew the files' form), and R_l raw/corrected as I read
  them (0.968 at a = 25); own_abs.png shows the driver/wave ratio near one to a = 132 (0.014) and
  1.105 at a = 49 (0.028), and the zero shift leaving the wave reference from a ~ 49 (8.7 at 132).
- CONFIRMED (arithmetic): step 1 used 0.798 card-h (0.2097 + 0.2064 + 0.1944 + 0.1875).
- ACCEPTED, the check's central reading (section 4): step 2 cannot end in a detected relativistic
  departure; its outcome is a bound X(a). What the track does: A12 says in plain words that the
  G3 result is the agreement with the Newtonian wave reference and its error, and that no
  relativistic departure is claimed from these runs (ruling 0061 item 8).
- ACCEPTED, R1 (the reference's own error): e_ref added to e; Delta R quoted on ng = 128. NOT YET
  DONE: the Newtonian particle-mesh leg (same particles, 64^3 mesh) - planned, deck change
  [TO VERIFY].
- ACCEPTED, R2 (seed term measured on Delta R): Newtonian seed-2 pair on processors (this session,
  after the seed-2 data D2a/D2b); GR seed 2 at 1 ppc (my change, A12, reason given there).
- ACCEPTED WITH A CHANGE, R3: the 64^3 members at eight per cell (2 097 152 particles, as the
  128^3/1 ppc partners), not one per cell: the 0.014 data existed (L0's), and the particle number
  stays fixed while the mesh changes. M64a queued (q0143); M64b's data on processors (D64).
- DONE, R4 (step-1 outcomes and the pointers of sections 2 and 10).
- OPEN, R5 (expected size of the leading relativistic correction with a locator): a duty before
  the step-2 numbers are read, not done this session.
- NOT CHECKED by the check and still open: Delta R in the corrected band (A11 compares the raw GR
  band with a gauge-free Newtonian band); A6's Mr values; A4's numbers. Listed in HANDOFF.
- Nothing WRONG found in the check. One wording I would sharpen [JUDGEMENT]: section 5's
  "the 5-41 per cent is the zero shift leaving that band" rests on one seed and 1 ppc; it is
  adopted in A12 as a statement about this box, not about the gauge in general.

State of runs read this session:
- M8 (q0127, B-20261201-143118-79d4c7a): segment 1 ran (job 6002, 50 min, t = 0-1.4375, peak 39.6
  GiB, no guard stop), segment 2 job 6009 pending. K1's memory window 40-48 GiB failed as written
  by 0.4 GiB so far (not refuted); K2, K3, G3-2 are judged at a = 64-132. Early band
  (B-20261201-172442-cf96c6d, m8_early.png looked at): at t = 1 (a = 2.25) M8 equals q0060 to
  1.5e-7 and q0107 to 0.26 per cent in amplitude; at t = 1.4375 M8/q0107 = 1.0046 and M8/q0060 =
  1.084, my prediction M8-e1 refuted as written; the cause, q0060 interpolated over 1.0 in t, was
  tested and holds (q0107 interpolated the same way is off by 7.7 per cent,
  B-20261201-172707-e07b702; the first attempt B-20261201-172638-cce6ad4 failed on my dump
  selection, on record). Rule: K2 at integer t only.
- 0.028 data at 128^3/8 ppc (B-20261201-124121-61d2b30): not ended at 09:25 (4 h 44 min, outer
  iteration 13 of at most 36, change of psi 2.3e-6 at the last logged one; J4's window is 4-8 h).
  J1-J3 are judged on its meta.json when it ends; J4 holds so far (not below 2 h, no memory failure).

## Batch 60 (lead, 2026-12-02 01:18-02:40 PST): step-2 members, data and Newtonian seed 2 read from the artefacts

No helper packages ran since batch 49; this lead read the runs that ended, each with a registered
reader and its figure looked at, against the predictions written before them.

| Package / run | Confirmed | Not confirmed / wrong | What the track does |
|---|---|---|---|
| 0.028 data at 128^3/8 ppc (B-20261201-124121-61d2b30; judge B-20261202-093150-8d5e089) | J1-J3 | J4 failed as written: 8.9 h against 4-8 h (not refuted) | A2 queued (q0157) |
| D64, D2a, D2b (64^3 and seed-2 data) | D64-a..c, D2-a..c; seed 2 realises 1.0785 of target (seed 1: 0.882) | - | M64b, S2b, S2a queued in one batch (q0158); e_seed mixes realisation and realised amplitude, stated |
| NS2a, NS2b (Newtonian seed 2) | NS2-a, NS2-b (351 snapshots at seed 1's times) | - | read by wave_seed.py |
| R^{N,wave}(seed 2) (B-20261202-093714-2f21ec1) | WS-a..c; seed scatter of the reference 0.005-0.054 at a = 16-66 | its figure carries seed-1 overlays (wrong labels for seed 2) | JSON used; figure option next session |
| L1 (q0141) | L1-a..c | - | L2's failure does not depend on sampling |
| L4 (q0142) | L4-a; A5 slicing criterion fails as I expected | L4-b refuted at a = 16 (0.044 > 0.04) | slicing term enters the bound; no claim (A12) |
| M64a (q0143) | M64-a, M64-b | - | the 0.014 half of e_M measured; M64b in q0158 |
| M8 (q0127, running) | segment 10 ended at t = 13.90 (a = 63) | disk: about 0.91 TB at its end against 0.64 TB stated | reported to orch (outbox 20261202T095251Z); nothing touched |

R5 of the independent check: written as SCOPE_G3 A13 at 01:39, before any step-2 number was read,
with the paper line checked by me (arXiv:1804.08577 `2ndOrderGW_rev.tex` L406-L411) and the kb's run.
The check's finding that the bound means something only beside an expected size is answered: the
horizon term is inside the reference by construction; the slicing-dependent remainder has no
prediction (stated, not hidden).

Error budget today (B-20261202-102725-67ee797, budget.png looked at): e = 0.044, 0.021, 0.034, 0.009,
0.046 at a = 16-66 against |Delta R| <= 0.026; four terms missing (OPEN.md).

## Batch 71 (lead, 2026-12-02 15:04-15:45 PST): q0157 (A2) and q0158 (M64b, S2b, S2a) read from the artefacts

No helper packages ran since batch 60. The two entries that ended were read with a registered
reader (`g3/step2/scripts/read_step2b.py`, B-20261202-230725-1760ffc), the budget rerun with the
three new terms (B-20261202-232541-75df202) and the constraint levels side by side
(B-20261202-232544-8eea4ec); step2b.png, budget.png and mr.png looked at.

| Package / run | Confirmed | Not confirmed / wrong | What the track does |
|---|---|---|---|
| A2 (q0157, B-20261202-173156-90320c8; 0.84 card-h) | A2-a, A2-b (G3-1 at 0.028: 0.99941-1.000001), A2-c (1e-5) | - | G3-1 closed at both amplitudes |
| M64b (q0158) | M64-a (0.028); M64-c at a <= 49 | M64-c failed as written at a = 66 (0.0565 > 0.04), not refuted | mesh term of e at a = 66 is 0.057, the largest |
| S2b, S2a (q0158) | S2-a; Delta R scatter smaller than R_rel scatter at 3 of 5 epochs | S2-b failed as written (no factor two at a = 25, 49), not refuted | e_seed measured (0.0001-0.010) |
| Budget (BU-a..c, written 15:05) | |Delta R| <= e at a = 16, 49, 66; <= e_conservative everywhere | BU-a failed; BU-b REFUTED at a = 25 (1.03 e) and 32 (2.4 e); BU-c failed at 25, 32 | no claim (A12); X(a) = |Delta R| + e there; the Newtonian PM term of the reference is the next measurement |
| G3-5 | 8-ppc members at 128^3 0.057-0.058 | M64a 0.103 > 0.10 at a = 132 (64^3) | ruling asked of orch (outbox) |

Departure on record: q0157 was read while `nrpic-run finish` hashed it (its chain ended at 12:05;
nothing wrote into it); q0158 was closed before the budget ran.

## Batch 72 (lead, 2026-12-02 18:55-19:55 PST): M8 (q0127) read from its artefacts

No helper packages ran since batch 71. M8 ended at 17:41 PST and was read with a registered reader
against predictions written before it (B-20261203-030511-ac62c8b; m8_final.png looked at); the budget
with M8 beside it (B-20261203-033830-2d9aff0; budget_m8.png looked at); M8's directory by kind
(B-20261203-030228-63008f6; m8_disk.png looked at).

| Package / run | Confirmed | Not confirmed / wrong | What the track does |
|---|---|---|---|
| M8 (q0127, B-20261201-143118-79d4c7a; 13.82 card-h) | G3-2 (1.012, 1.011, 0.998 at a = 64, 100, 132); K2 (1.0e-4); G3-5 (Mr 0.040); K1 guard and K_max; E2' | K1 memory failed as written (39.6 GiB < 40); K3 not read (catalogue too slow) | G3-2 closed; K3 needs a faster catalogue routine (HANDOFF) |
| Budget with M8 | 128/256 mesh term of the 0.014 member smaller than 64/128 at a = 25, 32, 66; a = 32 not covered | "<= 0.01 at a = 32" failed as written (0.0113) | term shown beside e (A12 unchanged); PM leg running for e_pm |
| PM leg (B-20261203-030147-148a354) | PM-a in part: both members started on a 64^3 Fourier mesh with 128^3 particles (the TO VERIFY of A12 R1) | - | next session closes and reads it (newton_wave.py on the 64^3 members) |

Departures on record: the M8 readings ran while its close (`nrpic-run finish`) had not yet been done
(the chain had ended; nothing writes into it); the session-bound finish was stopped and restarted
detached at the end (R46). The first PM-leg start (B-20261203-030017-e031838) had no restart files
and was stopped after one minute and restarted with them; the first reader try was stopped for its
read rate. All three are closed as stopped.

## Batch 77 (lead, 2026-12-05 08:03-09:30 PST): the PM leg and K3 read from the artefacts

No helper packages ran since batch 72. Both runs left running at the end of batch 72 had ended: M8's
close (B-20261201-143118-79d4c7a, 0.93 TB hashed, committed 90c67a4fa) and the PM leg
(B-20261203-030147-148a354, exit 0 at 13:20:42Z on 2026-12-03; closed this session, 113 GB hashed).
Every reading below was registered, closed, and its figure looked at; predictions were committed first
(2cb57520e).

| Package / run | Confirmed | Not confirmed / wrong | What the track does |
|---|---|---|---|
| PM leg (B-20261203-030147-148a354) read by wave_seed.py (B-20261205-162823-384dc6d) and newton_wave.py (B-20261205-162828-75a7098) | PM-a (64^3 Fourier mesh with 128^3 particles runs, exit 0); PM-d (the readers agree, ng 64, to 5 digits); PM-e (PM 64 band 0.9954 of PM 128 at a = 64) | PM-b REFUTED (e_pm is 2.5-5 times below the GR mesh term at a = 25-66); PM-c REFUTED by its first clause (e_pm(25) = 0.0013 < 0.006) | e_pm enters e (B-20261205-171234-35d33fc); quoted alone, not as the same quantity as the GR mesh term |
| Budget with e_pm (B-20261205-171234-35d33fc) | every A12 term measured; |Delta R|/e = 1.02 and 2.35 at a = 25, 32 (0.98, 1.66 with M8's term) | - | no claim (A12); X(32) = 0.037 (0.042); OPEN.md updated |
| K3 routine (halo_sorted.py; test B-20261205-160651-2cb5752) | T1-T3: identical catalogue to the bit on a planted box, four clumps found, the 50-clump not | - | used for K3 |
| K3 first try (B-20261205-161002-ff96350) | four catalogues computed; FoF 7-18 min each | a pool worker vanished at about 08:52 and its task was lost; nothing written | stopped, closed as stopped; second try in single-process streams |
| K3 second try (B-20261205-170615-ba105f2) and judgement (B-20261205-172713-4efb7a1; k3.png looked at) | five catalogues, none lost; K3 HOLDS (9/8, 11/13, 14/15, 8/15, 11/22 inside 2 sqrt(N) + 2); no rise toward the 128^3 counts | my cost prediction (8-20 min each) failed on the fast side (3.7-8.3 min); the judge script's first try failed on a numpy bool (B-20261205-172705-d50ba15) | K3 closed; the merged-group caveat (M8's largest group 3x q0060's at a = 121-132) recorded, untested |
| newton_wave.py `--s014/--s028` switch | reproduces reader 1's ng 64 values to 5 digits on the new pair | - | committed (645135196) |

Departures on record: the PM close ran detached (setsid) for 24 min while the K3 run read M8 beside it;
no analysis of the PM leg started before its close ended. The first K3 try ran 55 min and is on record
as stopped with its four timing lines.
