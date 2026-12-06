# Review of the wave-3 packages of F-hills (lead, batch 2a, 2026-11-21)

Lead of F-hills, worktree `wt/F-hills`, main merged at 9ce19873 (release core-v0.4). Checked from
the artefacts (run outputs, scripts, figures), not from the packages' conclusions. Predictions
of my checks (L1-L3) and their outcomes: `../JOURNAL.md`, entry of 2026-11-21T06:35Z, written
and committed (4dcca98f) before the checks ran. My script: `review_wave3/review3.py` (own
parsers and integrators; it imports none of the packages' readers). Labels as in the brief.

| Lead run | What | Outcome |
|---|---|---|
| F-20261121-063449-4dcca98 | L1: P1 trackers and horizons parsed from the raw files | merger at t = 48.8 M confirmed |
| F-20261121-063504-00f0743 | L2: arithmetic and S1 arrays behind the verifier's WRONG items | D3, D5, D6, D7 confirmed; SCOPING lines of D4 found |
| F-20261121-063520-abab33e | L3a: rerun of `eih/tests/test_eih.py` | 9 of 9, 346 of 346 values identical |
| F-20261121-063527-b4453db | L3b/c first attempt: own 1PN two-body and test-mass parabola | T5 reproduced; parabola check FAILED by my method (E_1PN = 0 imposed at pericentre) |
| F-20261121-063646-d826df4 | L3c second attempt (E_1PN = 0 at r0 = 1e4 M) | eih T4 reproduced to 1e-9 |
| F-20261121-063712-25981e0 | rerun of the verifier's ledger recomputation (`verify_g0/scripts/ledger_check.py`) from its registered outputs | 56 of 57 rows identical; row 57 has a stale locator (release core-v0.4 moved the paragraph) |

Figures read: `fig_review3_p1.png`, `fig_review3_g0.png`, `fig_review3_eih.png` (lead runs above);
`verify_g0/figures/fig_scan.png`, `fig_scales.png`; `fig_ledger_passages.png` of my rerun;
`eih/figures/fig_p1_q4.png`; `p1/figures/*` were read by p1 (I relied on my own figure).

## Packages finished since the last lead session

### verify_g0 (batch 1; `stage/G0/VERIFIER.md`, 20 claims, ledger C18, ten defects)

Confirmed by me:
- Its ledger recomputation reruns from its registered outputs to the same 57 rows (56 identical;
  row 57 differs only because `coord/INTERFACES/multi_puncture.md` was rewritten by core-v0.4
  after the verifier read it; the new text, lines 235-247, says "about 3100 slots with three
  finders", which is the verifier's own D5).
- D3 (G2 items sum to 131, 134.8 with the m/16 row), D5 (26.24 MiB per slot, 3122 slots), D6
  (4 q^(2/3)/2.085 = 14.14 at q = 20, 18.52 at q = 30), D7/N1 (a/R_curv 0.1993 at any time,
  0.0056 while bound, beta = 10 prograde; `fig_review3_g0.png` shows the bound-pair maximum
  flat near 5e-3 and the any-time value rising to 0.2 with beta), D4 (SCOPING l. 50, 114, 185
  named q = 10): all VERIFIED by run F-20261121-063504-00f0743.
- D5 further: g2mesh's card job (run F-20261120-222810-e408386, Slurm 4744, finished by me in
  nrpic-run; not yet analysed by its package) ran the q = 4 m/16 mesh with
  `max_nmb_per_rank = 3000` for 64 cycles at a peak of 78785 MiB of 81920
  (`m16_b16_s3000/athena.20261120-163047.log`), so 3000 slots fit one card and the largest
  q = 4 m/16 tree (2864) fits [VERIFIED by reading the log; the package's judgement pending].
- K12/D1 agrees with my wave-2b V9 (5.775 M, run F-20261119-145449-245e984).
- Its figures `fig_scan.png` (V7 lines against its own scans; the release-at-4 r_t points sit on
  V7, the 10 r_t points off it at r_p = 12-13 M) and `fig_scales.png` (plunge bound and the
  weaker separation bound; V^2 curves of the q = 10 start state in three readings) show what
  sections 1 and 4 say.
Not confirmed by me (not rerun): K1 (novelty; a search, judged by its limits), K2, K5 (its own
integrators; I reran only its ledger check), K13 scans themselves (I read their summaries and
figure), the kb searches.
Wrong in the package: nothing found. Its section-4 statement that V7 is right for its own
construction stands; the K13 verdict "PARTLY" is a statement about the plan, not about V7.

What the track does about each item the verifier marked WRONG, PARTLY or NOT DONE:

| Item | Verdict | Checked at the source by the lead | What the track does |
|---|---|---|---|
| K4 / D8 KHSR (1201.4794) not reproduced | NOT DONE | newton3/README.md:46-50 (energy combination only), :404-406 (non-parabolic orbits not done) | Accepted. SCOPING 5 (G1 (i)) now says so and plans one KHSR result (ejection against the eccentricity of the centre-of-mass orbit, ms.tex:1140-1152) at G1 with the newton3 driver (`e_orb`, processor minutes). G1 OPEN item. |
| K6 / D6 plunge bound read as a separation condition | numbers right, logic PARTLY WRONG | own arithmetic (L2d) | Accepted. SCOPING 4 amended; errata row 1.5 rewording asked of orch (outbox). |
| K12 / D1 r_p stated in Newtonian terms only | WRONG in effect | own V9 (wave 2b) and L2 | Accepted. SCOPING 3 and 6 give the GR turning points (9.25 M at q = 4; 5.77 M at q = 10, bound CM) and the rule for scan lines (GR parabola in the puncture reading). Note: correction listed for the note's resume (Sec. II text). |
| K13 / D2 V7 numbers not reproduced at r_p = 12-13 M with the plan's start rule | PARTLY | its figure and summaries; its H-k0 result (V7 reproduced with V7's own construction) | Accepted. SCOPING 4 quotes the percentages only with their construction and states that they are properties of it near the separation edge; SCOPING 3 requires one start state for the NR data and both references of a scan line. Errata row 1.5's "69 percent at 12 M" asked to be qualified (outbox to orch). |
| K14 / D5 "2864 is above the 2700 slots of one card" | WRONG as worded | L2b; core-v0.4 interface l. 235-247; g2mesh's card log (3000 slots at 78785 MiB) | Accepted. SCOPING 9 corrected: 2700 was the smoke input's limit; 3000 slots fit; q = 4 m/16 fits one card. |
| K15 / D3 G2 compute "about 120" | WRONG (131-135 before contingency) | L2a | Accepted. SCOPING 9: corrected sum, and a G2 plan of about 100 card-hours inside the 120 (the second large-r_p passage and the 3BH1 rerun move to G3), to be re-costed after P1's merger (below). |
| K16 / D4 SCOPING names q = 10 for the first passage | WRONG in SCOPING | L2e | Accepted. SCOPING 3, 6, 9 follow decision 0013 (q = 4); section 6 records P1 and its outcome; the q = 10 paragraph is kept as the wave-1 record. CHECKLIST C9 evidence amended. |
| N1 / D7 note main.tex:140 "small ... throughout" | WRONG | L2c | Accepted. Sentence corrected in `note/main.tex` (Sec. IV B); SCOPING 4 and 11, RISKS R5 carry the consequence; the ledger row (second number 0.199) listed for the note's resume (`note/JOURNAL.md`, lead entry 2026-11-21). |
| N2 / D10 inner retrograde point "still to be followed" | closed at D = 0.1 by the verifier | its run F-20261121-030155-1061bcb (summary) | Accepted; `note/main.tex` Sec. IV A corrected (the second inner point is not rerun). |
| N3 errata row 1.5 says "captured" for a plunge | wording | brief errata row read | Accepted; in the outbox to orch. |
| K3 / D10 BKRS "to about their stated accuracy" | generous | its numbers (0.015, 0.017 against 1 percent) | Accepted; note text now says "about one and a half times their stated accuracy". |
| K11 / D9 two precision remarks (0.9703 drifts; 97.1 is the first sample inside) | precision | its run F-20261121-030138-8d3ca16 (summary) | Accepted; ledger rows listed for the note's resume. |
| K20 / C18 table 3 not checked | for G1 | - | Table 3 goes to the G1 verifier. |

### eih (wave 3a; 1PN three-body reference)

Confirmed by me: the test suite (9 of 9, every recorded value identical, run
F-20261121-063520-abab33e); T5 with my own relative 1PN equation (radial eccentricity of a
Newtonian-circular binary 0.1217 at a = 30 m_b and 0.2080 at 20 m_b, equal to eih's); T4 with my
own 1PN test-mass integration and my own Schwarzschild quadrature (error of the relativistic
excess -0.393, -0.268, -0.196, -0.088, -0.035 at areal r_p = 8, 10, 12, 20, 40 M, equal to eih to
1e-9; Schwarzschild angles equal to 1e-12). Its P1 prediction figure (`fig_p1_q4.png`) shows no
model with a merger: every reference keeps |x1 - x2| above about 3.7 M to t = 300 M.
Not confirmed: the phase scans (scan, scan_far), the 1PN-consistent start states and their
`<problem>` blocks (not rerun), the claim that Bowen-York momenta are canonical 1PN momenta
(eih labels it TO VERIFY; it is a question for core).
Wrong: nothing found. One addition from my failed first attempt (run F-20261121-063527-b4453db):
imposing E_1PN = 0 at the pericentre instead of far away turns the 1PN parabola into a hyperbola
that deflects LESS than Newton at r_p = 8-40 M (excess error -1.1 to -1.6); this is eih's
"truncation ambiguity" in its starkest form and argues, with eih's request 1(a), that a
1PN-consistent start state must be built far out and integrated in, not matched locally.
Use: eih's trust ranges (1PN controlled beyond about 25 M areal, sign-and-size between 12 and
25 M, no reference inside 12 M) enter the plan; its P1 expectation ("m1 enters the GR capture
region") is moot because P1's binary merged first.

## Packages cut on 2026-11-20 (round 1; not reviewed in full, state for HANDOFF)

- **p1** (journal entries 0-4 and README; the intermediate analysis to t = 112 M was finished but
  uncommitted: committed by me, bb68684b). Its main result, the merger of the binary at
  t = 48.8 M, is CONFIRMED by my own parser (L1): separation below 0.1 M at 48.79 M; common
  horizon 0.2686 (finder 0, t = 48.81) and 0.2693 (finder 1, t = 49.06); beyond p1's range the
  remnant is closest to the heavy hole at t = 154.6 M (7.0 M coordinate distance) and recedes
  (16.9 M at t = 236). My prediction's clause "separation decreasing monotonically to 30 M" failed
  by a wiggle of 3e-4 M. Open in the package: analysis beyond 112 M when the chain ends; the
  resumed-chain predictions (entry 1); `REQUESTS.md` items (posted by me to orch and core).
  Cause of the merger [JUDGEMENT, TO VERIFY]: the members' resolution at m/8 (E3 measured coordinate
  speeds of 0.52-0.76 of the boost at the same resolution and gauge); no reference merges, and the
  gravitational-wave inspiral time is about 3400 M. Deciding test: the isolated binary at m/8 and
  m/16 for about 60 M (processor or card; next round).
- **junk_gauge** (committed to J4's prediction): E10 analyses ran (runs F-20261120-222403-b8dc28c,
  F-20261120-222415-137ada9) but E10's outcome is not yet in `nr_first/JOURNAL.md`; the junk of
  one member E/m = 7e-5 (range 4e-5 to 2e-4; runs F-20261120-222808-b65001c, -223018-a5c0838,
  -223121-c921d2d); J4 (junk of the three-hole data at P1's spheres) predicted, not measured. Not
  reviewed by me; to review when the package closes. Note for J4: P1's spheres also carry the
  merger signal after t = 48.8 M.
- **kerr** (everything uncommitted: JOURNAL entries 0-1 with predictions, `hrna_incl.py`, two
  tests, two scripts): no outcome yet. Left uncommitted as instructed; listed in HANDOFF.
- **g2mesh** (G2M-1 outcome committed; G2M-1b predicted; `scripts/card_analysis.py`
  uncommitted): its card job ran (above); the analysis of G2M-2 is not done (the m8_b32_s1150
  case aborted, rc 134).
- **note** (paused, committed): the G1 revision of `main.tex` is written; the registered rerun of
  `run_all.py`, the compile, the checker and the reading of the pages are not done. I added two
  text corrections and a list of ledger corrections (`note/JOURNAL.md`, lead entry). Requests of
  the note helper to the lead (WRITING_GUIDE allowed numbers eta m = 2 and 0.25, P = m/4, cells m/4;
  the outline split of the tests section): accepted, applied to `WRITING_GUIDE.md` by me.

## The G0 package

With VERIFIER.md (C18 for the plan: 20 claims, ledger tables 1-2 recomputed 57 of 57) and every
WRONG item corrected in SCOPING, the note's text and the risk list (or listed for the note's
ledger rerun, which does not change a G0 number: tables 1-2 change only by the precision remarks
D9 and the second alpha value), the G0 package is complete for an independent review under
decision 0016 item 4 [JUDGEMENT]. The harness verdict still fails on three wave-2 run
directories with moved-in outputs (waiver asked of orch since 2026-11-19, repeated) and on runs
in flight (P1's chain).

---

# Review of the packages finished in batches 2b and 3 (lead, batch 4a, 2026-11-21)

Lead of F-hills, main merged at 4b1194b1 (releases core-v0.4 to v0.6 on main). Checked from the
artefacts, not from the packages' conclusions. Predictions L4-L6 and their outcomes:
`../JOURNAL.md`, entry 2026-11-21T15:55Z (predictions committed in 2539625e before any check
ran). My script: `review_wave3/review4.py` (own parsers of trackers, horizons, history and
waveforms; own ADM 1PN Hamiltonian and harmonic EIH; own fixed-frequency integration; it
imports none of the packages' readers).

| Lead run | What | Outcome |
|---|---|---|
| F-20261121-155018-620fe7f | L4a-d: binary_conv separations, horizons, H-norm2 from the raw files; own 1PN and Newton | separations equal; my 1PN differs from the package's reference (below) |
| F-20261121-155353-e4d3354 | L4f: three 1PN variants of the isolated binary | package's EIH reproduced to 5e-5 M; the variants spread by 0.16 M at 20 M |
| F-20261121-155442-5f15a25 | L4e: rerun of binary_conv's registered analysis | identical in every key |
| F-20261121-155457-5f36517, F-20261121-155549-4359678 | L5, L5b: own FFI energy of P1's junk window | within 8 percent of junk_gauge; 75-83 percent of it is a steady emission |
| F-20261121-155605-7d21f63 | L6a: rerun of kerr T8 | identical (232 values) |
| F-20261121-155614-7997653 | L6b: rerun of kerr's 2402 analysis | identical (6772 values) |

Figures read: `fig_review4_bc.png`, `fig_review4_pn.png`, `fig_review4_junk.png` (lead runs);
`t8_bks_chart.png`, `fig_incld.png` (reruns); the packages' figures named below.

## binary_conv (batch 3; partial: R16n segments 2-3 and R12 queued)

Confirmed by me:
- The separations of P1, R8 (m/8 alone) and R16n (m/16 alone) in BC-3 to 1e-4 M at 2.5-20 M;
  the largest |s_R8 - s_P1| 0.0930 M at 20.94 M; Delta s ratios R8/P1 0.670, 0.812, 0.865 at
  7.5, 15, 20 M. So the m/8 binary decays like P1 without the heavy hole, and the m/16 binary
  does not decay over 0-7.7 M (Delta s 0.004 M against R8's 0.066 M at 7.5 M) [VERIFIED].
- Horizons: R16n member masses flat (0.12736-0.12768 in every search, fitted drift below 1e-5
  per M); R8 masses rise (absolute 1.3e-4 and 1.9e-4 per M). R8's H-norm2 sample 18292 at
  t = 0.5 (P1 5.99) and 10.9 at t = 1.0 [VERIFIED].
- The registered analysis repeats exactly (L4e); the Newtonian reference repeats to 1e-4 M.
Not confirmed:
- "R16n follows EIH within 0.006 M" as evidence of accuracy. The package's EIH-canonical
  reference is reproduced exactly by my EIH with the exact inversion v(p), but two other
  1PN-equivalent references from the same data (ADM Hamiltonian; EIH with the truncated v(p))
  differ from it by 0.019 M at 7.5 M and 0.158 M at 20 M (L4f). The members move at
  0.11-0.33 c, so the 1PN truncation is not sharp at this level. R16n lies +0.019 M from my
  ADM reference at 7.5 M, R8 -0.043 M.
- Hence the two-point order ">= 3.3 (deviation from EIH)" is not established: with the
  continuum Delta s(7.5) anywhere in the 1PN spread (0.004-0.023 M) the m/8 and m/16 errors
  give an order anywhere above about 1.2. The 3.96 from the Delta s ratio assumes a continuum
  Delta s of zero. Only the three-point (R12) or later R16n data decide the order.
- The verdict "m/16 survives 100 M" (BC-4 item 2) is an extrapolation from 7.7 M with an order
  not established; with p = 1.2 the m/16 merger would come near 110 M.
Wrong (small, corrected in this review, not in the package's files): the README and BC-3 give
fractional mass drifts (d ln m / dt: 1.0e-3, 1.4e-3 for R8; -7e-5, -5e-7 for R16n) labelled "per
M" as if absolute. My threshold (hrms < 1e-3) rejects 58 and 41 R16n searches whose masses are
within 1e-4 of the rest, so "found in every search" holds in substance.
What the track does: decision on P1b below (not submitted); the BC-5 check "refuted if R16n
departs from EIH by more than 0.05 M by 20 M" is replaced by the lead's decision rule P1b-D
(JOURNAL, this session), which needs no 1PN reference.

## junk_gauge (batch 2b; closed)

Confirmed by me:
- J4b's energy in the window u in [-35, 6] M: my own FFI gives 2.64, 2.48, 2.26, 2.35 e-6 M at
  40, 48, 70, 90 M, 0.92-0.95 of the package's; l >= 4 share 0.69-0.71 [VERIFIED].
- It arrives at the same retarded time at every sphere (outgoing radiation) [VERIFIED, figure].
- J4 "as written" refuted by P1's merger burst (my L1 of batch 2a shows the merger at 48.8 M;
  not recomputed here).
Not confirmed / qualified:
- The reading of the window's energy as the junk of the three-hole data. The cumulative
  energy rises quickly only over u of about -33 to -28 M (0.40-0.63e-6 M at the four radii)
  and then steadily at 5.0-5.4e-8 M per M at every radius to the end of the window (L5b):
  75-83 percent of the 2.2-2.8e-6 M is a steady outgoing emission, not a burst of the initial
  data. Its source is not identified; P1's numerically decaying m/8 binary (separation 4.95 to
  3.36 M by t = 30 M) is the likeliest feed [JUDGEMENT]. So for G1 T3 the three-hole junk is
  0.4-0.6e-6 M in its first 7 M of retarded time (l <= 8, FFI 0.2/M), with the window total
  2.2-2.8e-6 M as an upper bound in time and the l <= 8 cut as a lower bound in l.
- The single-member junk (E/m = 7e-5) and E10: not rerun by me (the package's figures read).
- The gauge recommendation (mass-scaled profile): a judgement; binary_conv tested the constant
  shift_eta = 2 at m/16 instead. The track keeps the constant gauge for P1b (comparability
  with P1 and with R16n) and moves the profile arm to the G2 gauge leg [JUDGEMENT].
Wrong: nothing found in the numbers.

## kerr (batch 3; closed)

Confirmed by me: T8 and the 2402 analysis repeat exactly from their registered inputs; the
figures show what the README says (InclD: L_z > 0 at beta = 0.52-0.68 one to three steps more
stable than the paper, the other families within one step; T8: the 'cks' runaway of the
retrograde a = 0.9 binary and the 'bks' chart following 'sch'). My own estimate of the slicing
pump has the package's coefficient 2M/r [JUDGEMENT].
Not confirmed (not rerun): T5-T7, R3, the scan itself, the spin trend and its reading, the
digitization of the paper's figures. Consequence for earlier results: geodesic_binary S4 (Kerr,
equatorial, chart 'cks') may carry the pump; it is not a G1 claim and is listed for rerun in
'bks'. The Schwarzschild results of T2 used 'sch' and are not affected.
Note on rule 9: `kerr/results/paper_2402_digitized.json` holds marker coordinates read from the
paper's figures, with locators (numbers, not the figures or the source) [JUDGEMENT: allowed];
named to orch for awareness.

## Packages still cut (not reviewed; state in HANDOFF)

p1 (analysis to 280 M; P1's chain ended DONE at t = 280 M on 2026-11-21 01:19 PST and is
finished in nrpic-run by me in this session), note (paused), g2mesh (`scripts/card_analysis.py`
uncommitted, left alone).

## Batch 5 (lead, 2026-11-21 afternoon): binary_conv's queued chains read; rule P1b-D

Rerun from the registered outputs: analysis F-20261121-202021-3c4321e over R8
(F-20261121-130358-6cf186a, to 20.94 M), R12 (F-20261121-153707-1eaa5d4, to 21.06 M) and R16n
(F-20261121-130351-04074e1, to 23.34 M); both chains closed in nrpic-run (completed; 60 and 52
files checksummed). Figures read: `fig_orbit_conv.png` (the m/12 curve lies under the m/16 curve
throughout; m/8 apart), `fig_horizons_H.png` (masses flat at m/12-m/16, rms H 6e-4, 1.4e-4,
4.5e-5 for m/8, m/12, m/16).

| binary_conv claim or prediction | verdict | what the track does |
|---|---|---|
| BC-1 item 2: R16n's Delta s(15) at most half of R8's 0.305 M | CONFIRMED (0.0865) | - |
| BC-4 item 2: R16n departs from EIH by at most 0.05 M by 20 M | WRONG (0.174 M) | replaced before the data by rule P1b-D (batch 4a); recorded as failed |
| BC-4 item 2: m/16 survives the 100 M of a passage ("merges after 500 M; even p = 2: 210 M") | NOT CONFIRMED; the extrapolation is refuted as reasoning: the decay left at m/12-m/16 does not shrink with resolution (stretch fit: merger at 93-97 M) | R16n extended to 120 M beside P1b (run B); RISKS R19 |
| R12 decides whether m/12 suffices (BC-5) | CONFIRMED that m/12 = m/16 for the binary alone within 0.002 M to 21 M | P1b at m/12 queued as the second resolution of the passage (run C, held) |
| member masses flat at m/16 (BC-1) | CONFIRMED (-3.9e-5, -5.5e-5 per M) | - |
| README "Results" table, separation at 20 M "(queued)" for m/16 | outdated | numbers above; README to be updated by the next binary_conv session |

Rule P1b-D: clause D1 holds (monotone 0.305 > 0.088 > 0.0865 M; p = 12.0; continuum loss
0.0864 M at 15 M); D2 applies only without R12 and would fail (0.196 > 0.10 M). P1b submitted
(F-20261121-203144-b2cf16b). Details and predictions: JOURNAL.md, batch 5.

# Batch 11 (lead, 2026-11-24): khsr_note reviewed; the card chains A, B, C read

## khsr_note (batch 6; closed; reviewed from its artefacts)

Rerun from the registered scan F-20261121-212757-77cdc15: `khsr_note/scripts/fig_khsr.py` (run
F-20261124-133112-db7d6b8) reproduces `khsr_note/results/khsr_checks.json` in all 1268 values;
`fig_khsr_ecc.png` read. K1 and K2 rederived by hand from KHSR's definitions (JOURNAL.md, batch
11, L-K) without the package's code. Source read: kb-data raw 1201.4794 v1 `ms.tex` 618-630,
737-778.

| khsr_note claim | verdict | what the track does |
|---|---|---|
| K1: E_bar = -2.667 at r_a/r_t = 100 (printed -2.7, ms.tex:746) | CONFIRMED (own derivation; r_a is the semi-major axis of the centre-of-mass orbit) | - |
| K2: start radii 12.22 and 17.42 r_t (printed 12.2, 17.4, ms.tex:624-626) | CONFIRMED (own Kepler and hyperbolic times at r_p = r_t: 12.22, 17.40) | - |
| K3a/K3b: no preference with the parabola; prograde ejection to 0.45-0.57 of P_dis and secondary preferred (0.08-0.15) at r_a/r_t = 100 | CONFIRMED from the registered outputs and the figure; matches ms.tex:756-769 qualitatively (KHSR gives no numbers there) | a second agent's check of K3 from the script and the scan is part of the G1 verifier (C18) |
| K3c/K3d: parabolic approximation within 0.012 except at D = 2 | CONFIRMED as stated (failed predictions on record) | - |
| P1 to 280 M (remnant at 6.99 M at 154.6 M, no common horizon, H flat, 2-3e-3 M radiated) | NOT RECHECKED by me in this session (numbers in `khsr_note/results/p1_280.json`, runs F-20261121-212240-c43f35f, -212441-1911b7d) | to the G1 verifier (C18) |
| Note v2 compiled (24 pages), figure run F-20261121-214141-256f945 | the copy into `note/` done by me (README section "Version 2"); compile and checker not repeated | `nrpic-stage verify` reruns the note's figure scripts |
| Cosmetic: right panel of fig_elliptic repeats the legend; floats after Sec. VI | open, small | note v3 |

## The card chains (decision 0026 item 4; JOURNAL.md batch 11: Q1-Q4, N1, N1m)

Registered analysis F-20261124-130009-33bef4d (`stage/review_wave3/b11_cards.py`, my own reader
over nrread's tracker join; figures `fig_b11_binary.png`, `fig_b11_health.png` read) and the
Newtonian references F-20261124-132934-375a163 (`b11_n1_tide.py`, `fig_b11_n1_tide.png` read).

| run, prediction (written before the run) | verdict |
|---|---|
| B (R16n extension), batch 5: reading E (minimum 2.5-4.6 M at 40-100 M, then a rise) | CONFIRMED: minimum 3.120 M at 73.9 M, 4.585 M at 107.85 M |
| B: no common horizon before 120 M; masses below 1e-4 per M | CONFIRMED to 107.85 M (the chain was cut there); masses -1.0e-5 to -5.5e-5 per M |
| A1: no common horizon of the members before 60 M | CONFIRMED (s = 2.74 M at 61.86 M) |
| A2: A within 0.05 M of R16n to 20 M | CONFIRMED at the edge (0.042 M) |
| A3: separated binary by 200 M | NOT JUDGED (A cut at 61.8 M; A2 continues) |
| A4: member masses drift below 1e-4 per M, no member near M | CONFIRMED for A; FAILS for C (1.2e-4 to 1.7e-4 per M) |
| A5: below 2864 MeshBlocks, fits the card | CONFIRMED (max 2584; 78787 MiB) |
| C: A and C agree within 0.02 M | CONFIRMED to 22.3 M (0.0023 M) |
| lead Q1 (merger at even odds) | WRONG: no merger |
| lead Q2 clause (A within 0.1 M of B to 61.8 M) | WRONG: -0.53 M at 60 M; cause not named (N1, N1m: tide plus heavier members match the size at 40-60 M, not the early part) |

Chains: A, B and C were cut by preemption (another user's `priority` partition, one job every
5-30 min for nights) and their segment caps; they are closed as stopped (A, C) and continued as
A2, B2, C2 from their newest restart files with restart files every 1-1.5 M (JOURNAL.md, batch
11, "Q4 decision").

## Packages still in progress

g2mesh (cut on 2026-11-20; G2M-1b prediction written, G2M-2/3 analysis not run): its untracked
`scripts/card_analysis.py` is committed in this session as work in progress, untested, following
decision 0030 item 1 (D's untracked tools of an open package), so that the worktree is clean for
`nrpic-stage verify`; the package's README and JOURNAL are not changed.

# Batch 21 (2026-11-25, lead; processors only, cards held by another partition)

No helper package has finished since batch 12: nothing of a helper to recheck. This section
records the lead's own reading of the card chain A2 and the horizon recheck of decision 0040 item
3, each against predictions written before the run (JOURNAL.md, batch 21, S1-S6 and H1-H4). A
second agent has not checked them: they go to the fresh G1 verifier (stage/G1/OPEN.md item 2).

| run | what | verdict against the prediction |
|---|---|---|
| F-20261125-170453-1175d44 (b21_a2_state.py; fig_b21_a2_state read) | A2 PARTIAL to 96.23 M: tracker copies, overlaps, appended outputs, separation, distances | S1, S2, S3 MET (join complete, overlaps <= 1.1e-12 M, outputs appended, 137/137 waveform samples); S4 = A2-1 REFUTED on timing (closest approach 2.110 M at 76.37 M, window 63-75 M); S5 MET (centre of mass 13.06 M from M, closing; A2-2 open); S6 MET to 96.23 M |
| F-20261125-170540-aa39bea, F-20261125-170632-5aa9786 (b21_horizon_recheck.py; fig_b21_horizon_recheck read) | every horizon statement of G1 rechecked by the failure signature; no run has the status file | H1 MET (no failed search at m/12, m/16); H2 REFUTED IN PART at the bands' second digit (R8 0.92e-3, C 1.71e-4), slopes identical with and without failed rows; H3 MET (P1 common horizon 48.81 M and 49.06 M accepted, trackers 48.79 M); H4 REFUTED as written for P1 (first three searches at t <= 0.125 M only; after 1 M within 0.70 percent) |
| F-20261125-170646-6dd4ae4 (b11_passage.py; fig_b11_passage read) | A + A2 and C against Newton | not a test; NR runs late against Newton (both members bound to M and to each other at 96 M; Newton's pair unbound by about 95 M) |

What the track does about the failed predictions: A2-1's timing failure is recorded and no cause
is named (B's own turn at 73.9 M and the tide of the passage are the comparison, not a test). H2
and H4 change wording, not conclusions: RISKS R4 now reads 0.9-1.7e-3 per M at m/8; P1's heavy
hole "within 0.7 percent after 1 M"; every horizon number carries "made without the diagnostics"
(R22; OPEN.md items 5 and 7). The decision on the passage (continue the chain as it is) and its
prediction are in JOURNAL.md, batch 21.

Runs closed: B (F-20261121-203156-03efdd3) finished as stopped (9.28 card-hours, 153 files
checksummed, 109.9 GB).

## Batch 25 (lead, 2026-11-25 late evening): A2 at its cap; the G1 verifier's requests

Artefacts read, not conclusions: A2's run directory (chain/events.log, the 21 segment logs, the
kept tracker copies, the horizon summaries, history and waveforms) through the registered
readers F-20261126-054946-a21f229 (b21_a2_state.py) and F-20261126-054957-6cdb7cf
(b11_passage.py); both figures read. VERIFIER.md (batch 22) read in full.

**A2 (q0001, F-20261124-210400-902c650), ended at MAX_SEGMENTS = 19 at 133.0 M, 11.15
card-hours (sacct, 21 jobs 5207-5349).** Confirmed: the join A + A2 is complete to 133.0 M (one
step largest gap; overlaps to 1.25e-9 M); waveforms complete. The batch-21 cap forecast holds
(125-140 M, 10-14 card-hours). Wrong in the track's predictions: A2-2 (the centre of mass did not
turn at 8-11 M by 115 M; at 133 M it is at 5.42 M and still closing, because the pair is
disrupted and m1 falls almost radially into M), A2-5's heavy-hole clause (1.55e-3 > 1e-3 by 133
M). Defect fixed: b21_a2_state.py drew its panels to a fixed 120 M; it now draws to the last
record (commit before F-20261126-054946-a21f229). Not confirmable now: the fates (m1 bound and
plunging, m2 marginal) are coordinate energies (R6) until the horizons show a merger of m1 with M.

**The verifier's requests (VERIFIER.md section 8) and what the track does:**
- (a) Fractional drifts. Applied: binary_conv/README.md row "member horizon drift, fraction of
  the mass per M"; CHECKLIST, STATUS, JOURNAL batch 25 say "fractions of the mass per M" for
  S6/H2 numbers (3.09e-5, -8.05e-6 over 65-95 M; m/8 0.9-1.7e-3; C 1.2-1.7e-4). RISKS R4 already
  said "fractional".
- (b) No order of convergence between the mesh members. Applied: binary_conv/README.md withdraws
  ">= 3.3" and states "m/12 and m/16 agree within 2.1e-3 M to 21 M; m/8 differs by 0.06-0.38
  M" (verifier F-20261125-175931-32701e4). The note's ledger row 194 (three-member "orders" 12,
  14.5) is to be reworded in note v3 the same way (OPEN.md item 3).
- (c) Newtonian pass of the centre of mass. Applied in wording: the three-body integration passes
  the centre of mass at 9.762 M at 104.34 M; 9.81 M is the two-body conic pericentre of the
  initial centre-of-mass state (9.8087 M), as SCOPING and G1/STATUS already call it ("conic").
  JOURNAL batch 11's A2-2 text ("Newton 9.81 M at 104.35 M") stays as written (append-only); its
  judgement does not depend on the 0.047 M.
- (d) p1_280.json's d_at_112. Checked in the source: khsr_note/scripts/p1_280.py line 63 stores
  np.interp(112.38, t, d) under the key d_at_112, so the stored 11.816 M is the remnant's distance
  at 112.38 M (khsr_note/JOURNAL.md line 94 says "at t = 112.38 ... 11.82 M"), not at 112.0 M
  (11.895 M, verifier). A label defect, not a wrong number; the key keeps its name in the
  registered output; any text that quotes it says "at 112.38 M".
- (e) F1, the heavy hole's two finder branches from 86.6 M: OPEN. Plan: A2's continuation carries
  `<fastflow> diagnostics = true` through `-i` (decision 0043 item 5) if the processor test R25
  holds; then each search of finder 2 has a status row (found, reason, iterations, expansion), and
  the branches are told apart by their mean expansion and flow iterations from 133 M on. The rows
  86.6-133 M stay "made without the diagnostics"; for them only the failure signature applies.
  A2-5's heavy-hole clause is already refuted as written (1.55e-3 by 133 M) whatever F1 decides.
- (f) Method behind "own residual 4.9e-7" and the baseline of "+0.32 percent": the baseline is the
  accepted search at 4 M (verifier reproduced 1.004190 there); the 4.9e-7 is not reproduced from
  the history (the ledger's raw m/16 value is 5.51e-7); the text is to say "5.5e-7 raw, about 30
  times below the uncorrected 1.6e-5" in note v3 (OPEN.md item 3).
- Junk-energy criterion (iii): the four radii agree within 19.8 percent: MET AT ITS EDGE
  (CHECKLIST C7).

## Batch 34 (lead, 2026-11-27 afternoon): A2 to 186.0 M; horizons from the status files; G1 package

No helper package finished since batch 25; this section reviews the card runs themselves from their
outputs (JOURNAL.md batch 34: predictions D34 written before any reader ran; outcomes there).
- A2 (F-20261124-210400-902c650): continuation q0069 from 133.0 M to 186.0 M, 25 attempts (17
  cut by preemption), 8 counted segments of the 9 allowed; ended because Slurm refused the next
  submission ("I/O error writing script/environment to file", chain/slurm-5492.out), the same
  failure at the same minute for C2. Closed `--status stopped` (checksums over about 724 GB in the
  background). The readers b21_a2_state.py and b11_passage.py ran unchanged to 186.0 M
  (F-20261127-232849-14345be, -232940-3f652bf); a new reader b34_horizons.py reads the finders'
  status files (F-20261127-232657-163727d; its first run F-20261127-232531-8d16e2c failed: the status
  rows end with `# <reason in words>` and nrread.read_table skipped every row). All four figures
  looked at.
- Confirmed from the outputs: the join has no gap to 186.0 M; the common horizon of m1 and M at
  137.5 M (finder 2 found at every search, mass 1.0053 -> 1.1137, its centre on M's tracker within
  3e-6 M); m2's horizon found at every search with its mass within 6.4e-4 of 0.12954; Newton's
  reverse fates. What is a coordinate reading (distances, energies with gauge velocities) and what
  the horizons show is separated in JOURNAL.md batch 34 and stage/G1/STATUS.md T4.
- Not confirmed: m2's fate (two-body energy within +-0.2 units of zero, depends on which mass of M
  is used and on the gauge velocities); the remnant's spin and the radiated energy (not computed);
  which heavy-hole branch of 86.6-133 M is converged (F1: the status file does not separate the
  branches, both "found" with equal mean expansion; the finder stops after a median of 6 flow
  iterations).
- Wrong and corrected: b11_cards.RUNS mapped B2 and C2 to the batch-11 runs that were stopped
  before they ran (F-20261124-135408-1e6db58, -141842-d5263e9); now the queued runs
  (F-20261126-052133-10f9a5f, -131751-89eaff8), so b11_passage draws C + C2 to 106.69 M (not judged).
- Wrong, listed: finder 0 reports "found" for 117 surfaces after 141 M with |mean expansion| up to
  23.7 (status file reason 0): a found flag that accepts such surfaces is a question to core
  (outbox, batch 34). b11_passage's member energies of m1 after the merger are meaningless (its
  distance to M is 1e-9 M) and it keeps M's pre-merger mass.
- The verifier's findings: F1 decided in part (above; stage/G1/OPEN.md item 5); F2-F4 and requests
  (a)-(f) as in batch 25. The verifier's rerun on the completed passage is the next session's.
- F-B2 (F-20261126-052133-10f9a5f) DONE at tlim 140, F-C2 (F-20261126-131751-89eaff8) stopped at
  106.69 M: health check only (trackers and history to their last time, no non-finite value);
  closed. Both are G2 material.

## Batch 35 (lead, 2026-11-27 evening): the verifier's part 2 and the gate review answered; A2 to 200 M queued

Read: `G1/VERIFIER.md` sections 10-17 (part 2, fresh agent, batch 34) with `G1/verifier-tail/`
(README, JOURNAL, scripts, results), `G1/GATE_REVIEW.md` (batch 34a, recommendation PASS WITH
RESERVATIONS, its own check F-20261128-013351-b85a9a5), decision 0048 item 2. My own check from the
artefacts: the A2 state reader rerun with the corrections below, F-20261128-020208-d7c6f1c (one
core, 15 s; fig_b21_a2_state read: title now from the chain's state, "ENDED at 186.000 M, chain
FAILED"; overlaps, separation and distances as in batch 34).

| Item (VERIFIER 16, 17; GATE_REVIEW 5) | My check | Verdict | What the track does |
|---|---|---|---|
| 16(a), 17(1): the record ends at 186.0 M, criterion (iv) says 200 M | `chain/events.log`: wall-clock stop at 186.002 M, then "sbatch failed" | CONFIRMED | 0048 item 2(a): not amended; continued to 200 M by q0091 (`continue_chain.sh --reopen`, new option for a run closed `stopped`; dry run passed); predictions D35-1..9 committed first (72543633f). C8 states the open clause |
| 16(b): m2's fate undecided in coordinates | S7 of F-20261128-020208-d7c6f1c at 186.0 M: d = 17.5297 M, v_rel = 0.3739 (radial 0.2445), M's tracker moves at 0.0358 | CONFIRMED (v_rel equal to the verifier's to four digits) | stated as undecided in C8, T4, OPEN; a gauge-invariant measure or a longer record is a G2 item |
| 16(c), 17(2): F1 decided for 86.6-131 M by hrms | S6: 618 searches of A2 with hrms < 1e-6 in 86.6-131 M, median 1.004216, range 6.4e-5, hrms at most 3.6e-8; the lower branches and the decline have hrms 1e-4 to 6.5e-4 (verifier's numbers; fig_t_branches) | CONFIRMED (my count 618 by a cut at 1e-6; the verifier's 825 by its own classes; the range 6.4e-5 against its "about 3e-5" of section 12 and "about 6e-5" of section 17) | F1 stated as decided there by the summary's residual [JUDGEMENT: hrms vanishes on a marginally trapped surface]; open during m1's approach; the polished-search test stays on the G2 list as the independent check |
| 16(d), 17(3): 'found' is not converged; m2's range includes an unconverged branch | S6: finder 1 has 421 accepted searches in A2 with hrms > 1e-2; with them removed m2's mass is 0.12939-0.12964; finder 0: 245 removed; member drifts 65-95 M on hrms <= 1e-2: 2.21e-5 and -3.4e-7 per M (3.09e-5 and -8.1e-6 with them) | CONFIRMED | drift fits of the reader now drop hrms > 1e-2; every horizon number of C8/T4 quoted with its hrms; core's answer (inbox, batch 35): `<fastflow> trapped_tol_<n>` in the core-v0.9 candidate makes 'found' require a small residual: for G2 runs |
| 17(4): "1.55e-3 by 133 M" | S6: the converged branch changes by 6.4e-5 to 131 M; 1.00444 at 133 M, 1.00531 at 135 M, at most 1.0161 (hrms 1.1e-2) before 137.4 M; the 1.55e-3 is the range of all accepted searches with hrms <= 1e-2 before 133 M, i.e. lower branch to approach | CONFIRMED; the batch-34 wording was wrong | restated in C8, T4 and OPEN; A2-5's heavy clause stays REFUTED (by the capture) |
| 17(5), GATE_REVIEW 5(e): the source of MeshBlocks 2584 | segment logs per run (S6.mb_and_memory): A 2374-2584 (segments 3 and 4, jobs 4866 and 4875), A2 1968-2514 ("Total" at the start of segment 5, job 5230; the largest end count 2444) | the verifier is right: 2584 is A's, not A2's; batch 34's reader joined A and A2 | corrected in C8 and T4 |
| 16(e): the capture's wave reaches only r = 40 M, no ring-down | not rechecked by me (the verifier's fig_t_branches d, fig_t_waves_overlaps a) | NOT CHECKED by the lead | stated in C8; the 200-M record carries the signal to about r = 54 M only (u = 137.5 at t about 200 M with r* > r), so a ring-down at the outer spheres needs a longer run: G2 |
| 16(f): A2-A2 overlap 1.25e-9 M at 104 M | S2 of F-20261128-020208-d7c6f1c: max overlap 1.248e-9 M, at the 104-M stretch of tracker 0 (fig panel b) | CONFIRMED | stated in C8 (restart round-off) |
| 16, to core: found flag on finder 1's 6-iteration branch | core's message `restart-parameters-and-finder-check` (acknowledged) | answered by core | for G2 runs: `polish_iterations_<n> = 100`, `mass_tol_<n> = 1e-5`, `trapped_tol_<n>` after reading column 16 |
| GATE_REVIEW 6 item 7: figure title PARTIAL | fixed in the reader | DONE | F-20261128-020208-d7c6f1c |
| GATE_REVIEW 6 item 7, C10/C11: schematics as of core-v0.3 | `note/scripts/schem_*.py` changed, run_all F-20261128-020409-a3edb04: the four items now green; every numbers JSON, ledger.tex and parameters.tex byte-equal to v2's (D35-N MET); both PNGs read | DONE | note v2.1 compiled (24 pages, 0 undefined references, 0 overfull boxes) |
| GATE_REVIEW 6 item 7, C17: note v3 with the passage | not done | OPEN | written once after the 200-M reading (OPEN.md item 5) |
| GATE_REVIEW 6 item 8: no `--full` checksum pass | not done (about 2 TB) | OPEN | listed for the orchestrator; the stage verify of this batch uses the cache |

Wrong in my own records and corrected: the batch-34 "1.55e-3 by 133 M", "MeshBlocks 1968-2584"
and "m2 within 6.4e-4" (above); the fixed PARTIAL label of b21_a2_state.py.

## Batch 41 (2026-11-28, lead): no helper package; the lead's reading of q0091 checked from the artefacts

No helper finished since batch 35. What this lead checked itself, from the raw files and not from
a report: the chain's `STATUS` (DONE) and `events.log` (each PREEMPTED job followed by its
resubmission), `sacct` states and ElapsedRaw of the thirteen jobs (2.69 card-hours), the segment
logs of jobs 5570-5676 for MeshBlocks (2206-2318) and card memory (peak 78789 MiB), and the
finder-1 status rows of 160.6-179.2 M (315 rows with |status column 10| above 0.01 (an integral of H over the surface, core's outbox 20261128T021500Z), area mass
0.12890-0.12918: the unconverged branch of batch 35, none after 186 M). Readers rerun on the
record to 200 M (F-20261128-160721-f0e18c8, F-20261128-160749-2ba694f); the three figures read.
D35-1..9 judged in JOURNAL batch 41: eight met, D35-1 failed in its segment count only.

| item | state |
|---|---|
| OPEN item 1, the 200-M clause (0048 item 2(a)) | MET (batch 41) |
| GATE_REVIEW 6 item 8, `--full` checksum pass | RUNNING (log `scratch/F-hills/tmp/stage-verify-full-G1-20261128-080654.log`) |
| GATE_REVIEW 6 item 7, C17: note v3 with the passage | not done; written once from the record to 200 M (next session) |

## Batch 42 (2026-11-28, lead): no helper package; G1 signed; checks of the lead's own records

No helper finished since batch 41. Checked from the artefacts, not from reports:
- The full checksum pass of G1 (pid 1346011) ended PASS: `[checksums] PASS 3915 output files:
  3915 hashed again (bytes read, 2039.15 GB), 0 taken from the cache`, 0 failed checks (log
  `scratch/F-hills/tmp/stage-verify-full-G1-20261128-080654.log`); VERIFY_RESULTS committed
  (5f1f2e3db). G1 is SIGNED by the orchestrator, pass with reservations (decision 0053,
  coord/GATES.md, tag `stage/F-hills/G1-pass-20261128`). Regenerating STAGE_REPORT.md now gives
  "FAIL" only because the verify commit predates main's merge (files changed since: coord/, the
  HANDOFF); the report was left as signed, not regenerated.
- WRONG in my own HANDOFF of batch 41: "C2 stopped at its cap". C2's `chain/events.log` and
  `chain/segment`/`uncounted` show 27 attempts, 18 uncounted, 9 counted of the cap 24; it ended
  FAILED by the Slurm submission I/O error at 04:17 PST 2026-11-27, as A2 did (corrected in
  RISKS R26, JOURNAL batch 42).
- NOT JUDGED BEFORE, seen now: fig_b11_passage (F-20261127-232940-3f652bf) shows the m/12 member
  off the m/16 track before 107 M (RISKS R28); prediction C42 for its continuation says what
  would refute the m/16 fates.
- WRONG in my own records, found by a test that could have confirmed them: F1 "decided for
  86.6-131 M by hrms" (batch 35; stage/G1 CHECKLIST C8, STATUS T4): the in-run upper branch
  (1.00421-1.00422, hrms 1e-8) is 6.5e-5 below the converged surface; polished and tight searches
  on A2's restart files agree with each other to 5e-9 (1.0042858, 1.0042781, 1.0042733 at 90, 110,
  128 M; F-20261128-183230-662ac2d, judged by F-20261128-190120-b4f091c; F42-2 refuted in its band).
  The G1 package is signed; the correction is recorded here, in JOURNAL batch 42, RISKS R25 and the
  line to orch, and goes into note v3. G1's reservation "horizon numbers quoted with their
  residual" stands; the residual hrms is now known not to bound the mass error at 1e-4.
- CONFIRMED (core's open item): a core-v0.5 card restart file is read by core-v0.9 the same way
  (F42-1: identical mass, same iterations).

## Batch 46 (2026-12-01, lead): no helper package; C2 to 200 M read; finder grid; own records checked

No helper package finished since batch 42. Checked from the artefacts, not from reports:
- q0113 (C2 to 200 M) ended DONE: chain/STATUS DONE, jobs 5811-5878 all COMPLETED in sacct
  (ElapsedRaw sum 29162 s = 8.10 card-hours), last segment finished at t = 200.000, cycle 76801.
  Closed with `nrpic-run finish` (background; 608 GB in the run directory, nothing deleted).
- WRONG in a record of my own wrapper: the continuation record that `continue_chain.sh --reopen`
  wrote into C2's manifest gives the reason "ended the chain at 186.0 M (decision 0048 item 2(a);
  batch 35)", the text of A2's continuation; C2 was cut at 106.69 M by the Slurm I/O error of
  2026-11-27. The manifest is left as written (a record of what ran); the correction is here and in
  JOURNAL batch 46. The wrapper takes its reason text from a fixed string: to be given a
  `--reason` argument before its next use (HANDOFF).
- CONFIRMED by a registered reader (b46_two_res, F-20261201-124822-9949682) and its figure, read:
  the two meshes give different fates (m/12: the pair merges with itself at 137.75 M; m/16: m1
  merges with M at 137.5 M). C42-1, -2, -3 refuted; -4, -5 met (bands of -4 missed low).
- NOT CONFIRMED, open: the history row at 123.281 M of C2 (volume rms of H 1.0e-2, the final
  output of a segment cut by the wall clock; volume 1.3724e8 against 1.3660e8 elsewhere). The 45
  other off-schedule rows of A and C are normal. Asked of core.
- CONFIRMED (G46-3 on the summary mass): core-v0.10's polished search at A2's 110-M file gives the
  heavy hole 1.004278127108, the value F42 got with core-v0.9 (1.004278127). The status file's
  area mass column differs from the summary mass by 2.1e-7 after polishing (1.004277919):
  two quantities, not a build difference; asked of core what each column is.
- CONFIRMED (PP46, F-20261201-130203-a828483, figure read): the pair alone at m/12 tracks m/16 to
  0.34 deg at 20 M; the passage's phase difference grows only after 40 M.
- NOT DONE: the finder grid at 200 M (two attempts failed: an outside SIGTERM on a loaded machine,
  then a stop at the session's end); the 110-M results stand (G46-1 met, figure read).

## Batch 56 (2026-12-01, lead): no helper package; q0129 read while it runs; phase plan; disk

No helper session finished since batch 46. What the lead checked from artefacts, with registered
readers written before their outputs were seen (predictions P56, P56-4, D56 in JOURNAL batch 56):
- CONFIRMED (F-20261202-053757-ad526bd, fig_b56_pair_alone.png read): the q0129 outputs to 105.18 M
  join R12 without a gap (R12 to 21.06 M, B12 from its restart 6); 2525 member searches each, none
  failed; the pair alone at m/12 departs from m/16 by -56 deg at 100 M. The b46 pair-phase numbers
  of the passage (+0.28, +1.35, -4.9 deg at 20, 40, 60 M) are reproduced by this second reader to
  0.01 deg. The figure's top panel shows the passage's post-merger phase (meaningless after the
  members merge at 137.75 M); it is not used.
- CONFIRMED: q0129's chain record (chain/events.log; sacct of jobs 5998-6043: eight COMPLETED
  segments, 6.68 card-hours, 10.5-10.7 M per segment); job 6050 pending at 21:30 PST.
- WRONG (own prediction): P56-1, P56-2, P56-4 refuted; D56-3 refuted in its first clause.
- NOT CONFIRMED: P46-1 and P46-2's 130-M clause wait for the chain's end.
- The EIH pair-alone reference (F-20261202-054247-1cf066a, figure read) uses the deck's numbers as
  given (no map from puncture to harmonic coordinates); its spread over readings is the result, not
  an error of the script: `eih.velocities_from_momenta` was checked on the deck's state by a smoke
  call before the run (velocities 0.120-0.250, ordered as the momenta).
- WRONG (own prediction P56-5a, P56-5c; P56-5b in one of four variants): the state-continued
  Newton/EIH references (F-20261202-055400-1b90d16, figure read; a first attempt
  F-20261202-055350-fe02508 failed on a t_eval outside the span and stays on record) do not give
  the runs' own fates; PHASE_PLAN option (c) withdrawn in that form (PHASE_PLAN section 5).

## Batch 60 (2026-12-02, lead): no helper package; the m/24 entry checked before entering

No helper session finished since batch 56. What the lead checked, each reader registered and its
prediction written first (P60-0, P60-0e, P60-1, P60-2, P60-3 in JOURNAL batch 60); figures read:
- WRONG (own estimate of batch 56, PHASE_PLAN section 2): the m/24 pair alone was costed at 13-18
  card-hours with "10-20 per cent more blocks". `athena -m` gives 4248 MeshBlocks at t = 0
  (F-20261202-092437-2f2e1f5), 2.4 times bin_m12; it does not fit one card and would cost 29-32
  card-hours. The batch-56 estimate was never tested before it was written into the ruling's
  request; a start tree would have shown it in a minute. PHASE_PLAN section 6 corrects it.
- CONFIRMED: the tree model is exact against `athena -m` at t = 0 on three decks (4248, 1966; and
  BC-0's earlier cases), and within -7.5 to +7.8 per cent of the segment-end counts of the m/16
  chains (F-20261202-092257-718e8f9; the 3-per-cent bound of P60-0a was too tight).
- CONFIRMED: card memory is set by max_nmb_per_rank, not by the blocks in use (58589 MiB at 2400
  slots in all six chains of 2400; 78787-78789 MiB at 3000).
- CONFIRMED from source: the initial data of every member are the same closed form (no elliptic
  solve), and the horizon masses at t = 0 agree to 5e-6 between m/12 and m/16
  (F-20261202-093453-5ee7ea6); m/8 differs by 1.7e-3 (P60-2a refuted for m/8).
- NOT CONFIRMED (waits): q0129 at 125.12 M (job 6067 pending): P46-1, P46-2's 130-M clause, P46-3,
  D56-3's 140-M clause. The m/12 rows after 21 M in b60_pair_start come from it while it runs.
- Defect fixed in this session: b60_pair_start's first pass read no horizon masses (column name);
  rerun, both runs on record.

## Batch 61 (2026-12-02, short lead session; no helper packages)

No helper package finished since batch 60; nothing to review from helpers. Checked by the lead from
artefacts: the two 1.2-m decks on the comparison's build (P61-0 MET, F-20261202-104037-ef6bdb5, reader
F-20261202-104927-54ca2d3, figure read); two failed attempts of the same test recorded as my test
design (F-20261202-103731-fcc914d, F-20261202-104008-aba9df7). Decision 0072 item 5 recorded in
`stage/G2/PHASE_PLAN.md` section 7 and CHECKLIST C2/C7. Entered: q0162 (bin_m24r12); bin_m16r12 waits
for q0129 (chain limit). G0/G1 signed; G2 not complete (the passage item not met on the 1.8-m family).

## Batch 64 (2026-12-02, short lead session; no helper packages)

No helper package finished since batch 61. Checked by the lead from artefacts: q0129's chain log
(STATUS DONE at tlim 140, 12 segments) and its outputs read by a new registered reader
`stage/review_wave3/b64_pair_close.py`, written and committed with the predictions (P64) before it
ran. Its first pass (F-20261202-141355-94d7541) had a defect of mine: the orbit-from-extrema
section found one interior extremum per mesh and wrote no half-orbit (each orbit has a single
pericentre inside 15-136 M); fixed by taking the record's end maxima (flagged as lower bounds) and
rerun (F-20261202-141448-22e24f6); every number common to the two passes agrees. Cross-checks: the
diff table at 20-105 M repeats batch 56's and batch 60's readings to the printed digits (dphi +0.34,
-6.06, -34.8, -56.0, -59.5 deg; da 0.078, 0.159, 0.705 M); m/16's separation at 130 M (4.855 M)
equals the 4.85 M of batch 46. Figure fig_b64_pair_close.png read. Verdicts in JOURNAL "Outcome P64":
P46-1 MET, P46-2 (second clause) REFUTED, P46-3 MET, P64-1 MET, P64-2 REFUTED, D56-3 140-M clause MET.
Entered: q0166 (bin_m16r12). G0/G1 signed; G2 not complete: PLAN section 9 lists what it lacks.

## Batch 75 (2026-12-04, lead session; no helper packages)

No helper package finished since batch 64. Checked by the lead from artefacts:
- Both chain logs (q0162: STATUS DONE at tlim 30, 7 counted segments and 2 preempted; q0166: DONE, 4
  counted and 1 preempted) against sacct (5.9117 and 2.9761 card-hours over 9 and 5 jobs); both
  closed with `nrpic-run finish` (95 and 69 files hashed, 19.64 and 15.19 GB).
- A new registered reader, `stage/review_wave3/b75_pair12.py`, committed with prediction P75-M
  before it ran. It reuses the b64/b60/b11 readers and reads the new runs (F-20261204-114833-4a5537b).
- Cross-checks against earlier readings: the bin_m12 - bin_m16 row at 30 M repeats batch 60 and
  batch 64 to the printed digits (dphi +0.972 deg, ds +0.0239 M, de -0.0522, da +0.1589 M). The t = 0
  member masses of the new runs repeat P61-0's start test to 7 digits (0.1274282 and 0.1276654;
  0.1274273 and 0.1276655). The peak memory of every older chain repeats batch 60's slot table.
- Figures fig_b75_pair12.png and fig_b75_memory.png read: the m/24 and m/16 curves overlap at both
  regions, and m/12 departs.
- One defect of my own wording, recorded: P61-2 said "at 30 M", but a +-2 M fit cannot reach the end
  of a 30-M record. The reading uses 27.75 M, compares with the reference at the same time, and gives
  the slope estimate for 30 M as a JUDGEMENT. The pass does not depend on that choice (factor 2).
- Verdicts are in JOURNAL "Outcome P61 and P75-M": P61-1 MET, P61-2 PASS (my expectation of a fail
  refuted), P61-3 below its band (the region does not matter), P61-4 MET, P75-M REFUTED for the m/24
  deck (memory per slot depends on the deck kind).
- Not entered: the 80-M member (asked of orch; decision 0075 item 9).
- G0 and G1 are signed. G2 is not complete (PLAN section 10).

## Batch 76 (2026-12-04, lead session; no helper packages)

No helper package finished since batch 75 (no package session of this owner ran in between). Checked by
the lead from artefacts:
- Before the 80-M entry: the start file hills.00012.rst exists (5192132429 bytes, 17:33 PST 2026-12-03)
  and the parent's last tracker row is at 29.99999999997817 M; the build bc-ak05-gpu, the deck and the
  wrapper have the sha256 of q0162 and q0129 (2512c8d5..., 9e8153c0..., 4e67e306...). The resume form is
  the one q0129 used (B12 continued from R12's file 6 and wrote files 7 onward).
- The clump-alone smoke test (F-20261204-133725-31ae175) read by a new registered reader
  (F-20261204-134113-c816cb0): the particle sum equals make_ic's M0 (1.030106488), the central lapse
  is within 3.1e-4 of make_ic's alpha_c (0.80939 against 0.80908; why it differs is not
  tested: alpha_probe may sample a cell centre rather than r = 0 [TO VERIFY]), and the profile's end radius equals rbar_s (8.94 M). fig_clump.png read.
- Verdicts: P76-3a MET. P76-1, P76-2 and P76-3 wait for q0177 and q0178.
- G0 and G1 are signed. G2 is not complete (EVIDENCE.md, OPEN.md, PLAN section 11).

## Batch 78 (2026-12-06, lead session; no helper packages)

No helper package finished since batch 76. Checked by the lead from artefacts, not from earlier text:
- New reader `stage/review_wave3/b76_pair80.py` (from b75_pair12.py, which is kept unchanged). Before use
  it was run on the 30-M data alone and compared number by number with b75_pair12.json of
  F-20261204-114833-4a5537b: 169 numbers, max difference 0.0 (F-20261206-135735-cd775d3, R78-0 met).
- The join of q0162 (0-30 M) and q0177 (30-80 M): 61464 tracker samples, largest gap one step (1.30e-3 M),
  none across the join; the live tracker file of q0177 holds only the last segment (32 rows), the rest
  comes from `trk_keep/` copies, as for every chain on core-v0.5. bin_m16's first minimum, recomputed
  from its trackers cut at 80 M, repeats the quoted 73.9 M and 3.120 M (73.906 M, 3.1199 M).
- P76-1 judged on the m/24 tracker times as written, and on bin_m16's tracker times as b75 did: the
  maxima agree to 2e-4 deg and 2e-9 M. Figures fig_b76_pair80.png and fig_b76_cost.png read.
- The clump-alone reading: read_clump.py as written (F-20261206-135821-3a00e1e) and a judge script
  b78_clump.py (F-20261206-140026-c8fccae) that recomputes the r10 slope from the same radii (difference
  0.0) and evaluates every sub-clause of P76-3b..e. fig_clump.png and fig_b78_clump.png read.
- A defect of my own, recorded: P76-3b and P76-3d were written without reading docs/TESTLOG.md, which
  already records a core oscillation of this very model (y_c 0.819, 1e4 particles, compensated filter)
  that saturates at a lapse half-swing of 0.015-0.022 after 500 M. The run repeats it (0.018-0.023 at
  400-1000 M). The lapse band of P76-3b (0.80-0.82) and the expectation of P76-3d were therefore wrong
  beforehand; the clauses are judged as written all the same.
- Verdicts (JOURNAL batch 78): R78-0 MET; P76-1 HOLDS in all four clauses (expectation bands refuted);
  P76-2 HELD (card-hour and tree bands missed low); P76-3b FAILED (lapse clause), P76-3c FAILED, C8
  FAILED by P76-3d, P76-3e HELD.
- G0 and G1 are signed. G2 is not complete (EVIDENCE.md, OPEN.md, PLAN section 12).
