# future/round1/check256 journal (helper of E-stoch-inf, batch 76): independent reading of the 256^3 sign pair

Decision 0088 item 6: a second agent reads the 256^3 sign pair from the dumps before the note cites it.
Given: run E-20261203-230847-1d537e6 (q0169, USR256P, noise_mode_scale = +1) and run E-20261203-075439-80616ef
(q0170, USR256M, -1), deck `future/round1/inputs/usr256_pair.athinput`; the comparison member USR128S (s = 1) of run
E-20261202-052337-ff9c6f1 (q0147, deck `usr128_s.athinput`, which differs from the 256^3 deck only in the mesh and the
lean dump list: checked with diff), and its s = 1/2 partner USR128Sh. Read before this entry: CLAUDE.md, the charter
to "Owners", brief lines 445-465, decisions 0010 and 0088, round1 JOURNAL entries 1 to 6 (entry 6 to the end of its
predictions and its smoke line), the two decks, the run lists, the three card runs' manifests (status, purpose,
card-hours only), the dump headers (below) and the `.modes` records of the last dumps. NOT opened: pair256.py, its
outputs, the round1 journal after entry 6, STATUS.md, HANDOFF.md, the note.

## entry-1 (2026-12-04 13:40 UTC): what I expect for (a) to (d) of round1 entry 6, and what would refute the lead's reading

Definitions I will use (my own reader, `scripts/check256.py`, written from coord/INTERFACES/scalar_field_2.md
section 4 and multi_field.md section 6): h_ij = gt_ij - delta_ij (the dump names gxx..gzz); Fourier coefficient
h(n) = FFT/N^3 (box mean, the same normalisation at 128^3 and 256^3); TT projection with the continuum direction
n/|n|; power of a vector = sum_ij |h^TT_ij|^2; shell = integer |n|^2; classes of a vector (sorted |n_i|, a <= b <= c):
axis (0,0,c), face (0,c,c), body (c,c,c), generic (all else). E = (h(+) + h(-))/2, O = (h(+) - h(-))/2 per vector.
128^3 decomposition from the amplitude pair: A128 = 4 h(1/2) - h(1) (first order, up to -C/2), B128 =
2 (h(1) - 2 h(1/2)) (second order, up to +3C/2). Last dump: number 00004 of each member.

Already seen before writing (so not predictions): every dump header of the four members. Both 256^3 members have
five dumps, NRSFDMP2, one MeshBlock, 16 variables named phi Pi chi K gxx gxy gxz gyy gyz gzz Axx..Azz in order,
cycles 0, 426, 851, 1276, 1702 and times identical between the signs; the last dump is at t = 10.437508874065651 =
tlim in all four members (128^3 at cycle 851), so the 256/128 comparison is at the same time to the last bit. The
batch status files say rc = 0 for both members.

Physics I use [JUDGEMENT]: no tensor sources in the deck (no noise_tensor key), so the first-order TT part is only the
stencil leak (the TT shadow, in the continuum projector, of the stencil's d_i d_j of scalar modes); nghost = 4 is the
sixth-order stencil (python/nrpic/scalar_field.py D1_COEF, D2_COEF). Its symbol errors at k h = pi/2 (|n| = 32 on
128^3): first derivative -6.6 per cent, second -1.8 per cent; at k h = pi/4 (|n| = 32 on 256^3): -0.15 and -0.04 per
cent. A leak tensor of the size (d1^2 - d2)/k^2 is then about 11 per cent of k^2 at |n| = 32 on 128^3 and 0.27 per
cent on 256^3, a factor about 40 in amplitude, 1600 in power; at |n| = 16 the factor is the asymptotic 64 (4096 in
power). The scalar amplitude per mode at the last dump is |R| = 0.014-0.025, flat in |n| to 32 (usr.sf.00004.modes),
so the second-order source of the low shells is weighted towards the highest injected shells (|n| 20-32), where the
128^3 first derivatives err by 1-7 per cent.

- (a) Holds (it is in the headers already; I will re-check the names in my reader).
- (b) If O on face/generic shells with 16 < |n| <= 32 is the leak, TT128/O256 per class-shell lies between 300 and
  10^4, median of order 2000 (larger at |n| near 16, smaller near 32). The prediction as written (factor at least 30)
  then holds with a wide margin. As written it is refuted by a factor below 10; I judge it on every class-shell of the
  band (the strictest reading) and on the band sum.
- (c) E256/TT128 on the four shells |n|^2 = 1, 2, 3, 4 above one, by +3 to +15 per cent (the 128^3 member under-
  represents the gradients of the shells that feed the low ones). Not sure the 10 per cent clause holds on all four:
  about even odds that one shell lies between 10 and 15 per cent. Refuted as written above 25 per cent on a shell.
- (d) The first face/generic class-shell with O > E lies at |n| between 18 and 32, most likely 20-26 (the leak grows
  about as |n|^12 times the scalar power, so a 4096 drop in the leak moves the crossing by close to a factor 2 from
  the 128^3 value near 12), or there is none to |n| = 32. Refuted as written if it lies below |n| = 14.
- What else I expect and what would undercut the reading even where (b)-(d) hold numerically:
  (e) O is the leak: on band shells where O dominates, O256 per vector is parallel to the 128^3 first-order part A128
      (median cosine over a class-shell above 0.9 once the half-cell phase of the two meshes is removed). A median
      below 0.5 would say O256 is not the mesh-scaled leak of the same modes.
  (f) On the axis and body-diagonal classes (no static leak) and on the low shells O/E is of third/second order,
      about |R|^2 ~ 1e-4 to 1e-3 in power. O/E above 1e-2 there would be an odd part that is neither leak nor third
      order.
  (g) E is the induced part: E256 equals |B128|^2 per class-shell within 20 per cent on the shells where B128
      dominates A128 at 128^3 (|n| <~ 10), and the per-vector cosine E256 with B128 is above 0.9 there.
  (h) The scalar sector is first order: for chi, the odd part dominates the even part by a factor of order 1/|R|^2
      ~ 1e3 in power on every shell |n| <= 32.

## entry-2 (2026-12-04 13:58 UTC): the reader's test on a synthetic pair with a known answer (before it runs)

`scripts/check256.py selftest`: synthetic NRSFDMP2 dumps written by the script, a "256" pair at 32^3 (signs +1 and -1)
and a "128" amplitude pair at 16^3 (s = 1 and 1/2), all fields band-limited to |n_i| <= 6 so both meshes hold them
exactly. A = 62 real TT plane waves (amplitude ~1e-6, own polarisation basis from cross products, distinct vectors)
plus 150 scalar waves k_i k_j f + delta_ij g (~1e-3, which must project out); B = 62 TT waves (~3e-5) plus 150 scalar
waves. One hand-known wave: h_xy = 2e-6 cos(3z), power (2e-6)^2 on the axis shell |n|^2 = 9 (plus whatever other A
waves fall on that class-shell). Analytic power per class-shell: amp^2 per real wave (two vectors, coefficient amp/2,
sum pol^2 = 2). Prediction: T1 my reader equals nrpic.scalar_field.read_dump bit for bit on two synthetic files and on
the real USR128S last dump (gxx, gxy, gyz, gzz, chi); T2 the TT power where no TT wave is planted is below 1e-22
(round-off of 1e-3 scalar parts); T3/T4 E = B, O = A, B128 = B, A128 = A per class-shell to 1e-12 relative; T5 the
per-vector cosines across the two meshes are 1 to 1e-12 after the half-cell phase, and clearly below 1 without it
(control, min about 0.6 for |n_i| sums near 9); T6 the class counts of the 16^3 mesh equal a brute-force enumeration.
Refuted by any of these failing (the script exits non-zero).
- Outcome of the first try (run E-20261204-134235-a84c822, failed, exit 1): a Python scoping slip in the synthetic
  vector list (NameError before any test ran). Fixed; the prediction above stands unchanged for the rerun.
- Outcome of the second try (run E-20261204-134256-ab208dc, failed, exit 1): T1 HOLDS (0.0 on the synthetic files
  and on the real USR128S dump), T2 HOLDS (3e-33 of TT power where none is planted), T6 HOLDS (0 mismatches, four
  classes), T7 HOLDS (4.000000000012e-12 against 4e-12). T3/T4 FAILED AS WRITTEN: largest relative deviation 1.4e-11,
  not 1e-12 (the script's own bound, 1e-10, passed) [JUDGEMENT: the round-off of scalar parts 1e4 larger than the
  1e-6 TT waves, the level T2 shows in the same run; not tested further]. T5 FAILED: cosine min 0.41, and the control
  without the phase also 0.41. Cause found by reading my code, not by a run: the cosine statistic included every
  vector with any power, so class-shells were dominated by vectors that carry only round-off (no planted wave), whose
  cosines are random. A test-design slip, not a reader result. Change: the selftest cosines take only vectors with
  power above 1e-20 in both members (planted waves give >= 1e-13 per vector); the real-data cosines keep every vector
  (all |n| <= 32 carry injected modes) and are read with that in mind on the axis and body classes. Prediction for the
  rerun unchanged: T5 cosines 1 to 1e-12 with the phase, the control clearly below 1.
- Outcome of the third try (run E-20261204-134344-90d37df, completed, PASS by the script's bounds): T1, T2, T6, T7
  as before; T5 cosines 1 - 2e-16. My control prediction FAILED: without the half-cell phase the cosine is also
  1 - 2e-16. Reason (my error in the prediction, seen in the formula): |sum conj(X) Y| is blind to an overall phase per
  vector, and the half-cell phase is one factor per vector. So the |cosine| tests the tensor direction per vector,
  not the phase. Added the signed statistic Re(sum W conj(X) Y)/(|X||Y|), which is +1 only when the two meshes agree
  in phase as well (the leak should be a positive real multiple across meshes, the induced part equal); the control
  must now fall below 0.99. Prediction for the fourth try: Re-cosine 1 to 1e-10 with the phase, the no-phase control
  below 0.99, everything else as in the third try.
- Outcome of the fourth try (run E-20261204-134422-0b9af65, completed, PASS; `fig_selftest.png` looked at: every
  measured class-shell power on the analytic line from 3e-13 to 7e-9, deviations 1e-17 to 4e-11, TT power where none
  is planted 1e-40 to 1e-33): T1 0.0 (synthetic and the real USR128S dump), T2 3e-33, T3/T4 1.4e-11 (above my
  1e-12, as in the second try), T5 |cosine| and signed cosine 1 - 2e-16, control without the half-cell phase 0.707
  (signed; the |cosine| control is 1 by construction), T6 0 mismatches, T7 4.000000000012e-12 against 4e-12. The
  reader is ready. The predictions for the real pair are those of entry 1, unchanged.

## entry-3 (2026-12-04 13:50 UTC): the pair read (run E-20261204-134445-f6f5a18) against entry 1; what I did not expect

Run E-20261204-134445-f6f5a18 (`check256.py read`, 4 cores, 25 s; inputs the four last dumps with sha256 in the
manifest; outputs `check256.json`, `fig_check256.png` looked at). Everything below is from that run.
- (a) HOLDS: both 256^3 members NRSFDMP2, one MeshBlock, 16 names in deck order, last dump cycle 1702 at
  t = 10.437508874065651 in both, same as the 128^3 members' (cycle 851).
- (b) HOLDS as written. TT128(s=1)/O256 on the 648 face/generic class-shells with 16 < |n| <= 32: min 61.6 (n2 = 940,
  generic, 48 vectors), median 1536, max 2435; band sum 1308; only that one class-shell below 300 (next 463), 108
  below 1000. Medians per |n| bin: 921 (16-18), 1444, 1708, 1841, 1780, 1577, 1291, 980 (30-32). My range (300-1e4,
  median ~2000) held except at n2 = 940 (one class-shell): there the 128^3 first-order part A128 is 60 times smaller
  than on the neighbouring shells (8.9e-31 per vector against 3-9e-29) while O256 is only 4 times smaller, and the
  signed cosine O256/A128 is 0.67 (neighbours 0.96-1.00): a near-zero of the 128^3 leak for that direction
  (|n_x| = 30, k h = 1.47 on 128^3), not a feature of the 256^3 odd part [JUDGEMENT].
- (c) HOLDS as written, and MY prediction FAILED: E256/TT128 - 1 = +2.3e-4 (n2 = 1, axis), +4.0e-4 (2, face), -4.2e-5
  (3, body), -4.0e-4 (4, axis); four-shell sum +2.9e-4. I expected +3 to +15 per cent from the 128^3 gradient error of
  the feeding shells; the low-shell induced part is mesh independent to 4e-4. My reasoning about what feeds it was
  wrong; not investigated further.
- (d) HOLDS as written; my expectation held: the first face/generic class-shell with O > E is n2 = 553 (|n| = 23.5,
  generic, 96 vectors, O = 3.36e-30, E = 3.03e-30 summed); the same with face and generic summed per n2.
- (e) HOLDS: |cosine| O256 with A128, median over the band's face/generic class-shells 0.997 (lowest class-shell
  median 0.77), signed 0.987 (lowest 0.60, the n2 = 940 shell's 0.67 among the low ones). A dip of the cosine to
  0.57-0.9 at |n| 8-17 (figure, bottom middle) where the odd part changes character (next item).
- (f) FAILED as I wrote it: O/E on axis and body classes to |n| = 32 has median 8.9e-3 and max 0.091 (n2 = 196, axis),
  above my 1e-2 line; on the low shells (|n| <= 4) O/E is 1.5e-7 to 2.9e-6 on axis/body and 3.4e-6 to 2.5e-5 on
  face/generic. My line was set on a guessed third/second ratio; the run itself shows the third-order level where no
  first order exists: just above |n| = 32 (no injected modes) O/E is about 1e-2 on every class, rising to 1 at |n|
  about 55. So axis/body O/E of 1e-2 to 1e-1 at |n| 14-30 is of the size of the third order measured next to it
  [JUDGEMENT]; it does not show an odd part that is neither leak nor higher order.
- (g) HOLDS: E256/B128 on the 97 class-shells with |n| <= 10 where B128 > A128: median 0.996, range 0.837-1.056;
  signed cosine E256 with B128 >= 0.990, median 0.9993. Over all |n| <= 32 (figure, bottom left) E256/B128 stays
  within about 0.75-1.25 with most points within 10 per cent: the even part at 256^3 is the induced part solved from
  the 128^3 amplitude pair on every shell to 32.
- (h) FAILED as I wrote it (wrong in the safe direction): chi odd/even power per shell min 1.2e7 (|n| near 10), median
  3.4e9, not about 1e3. My estimate took the `.modes` R (continuum units, R_k H*^(3/2)) for a per-mode coefficient;
  the per-mode coefficients are much smaller. Beyond |n| = 32 chi odd/even is 1e-3 to 1: no first order there.

Not expected, located by shell (before reading anything of the lead's):
- U1. The odd part on the LOW shells is not the stencil leak. On every class-shell with |n|^2 <= 40 (axis and body
  included, where a static leak of a scalar mode vanishes by symmetry) A128/O256 = 1.6-2.6 in power (mostly 2.0-2.25)
  with signed cosine +0.96 to +1.00. A stencil leak would fall by more than 1e4 in power from 128^3 to 256^3 at these
  k h and would vanish on axis/body vectors. Its size: O/E = 1e-7 to 2e-3 there. What it is is not established: it is
  small (O/E <= 2e-3 to |n|^2 = 40) and does not touch (b)-(d), but "O is the leak" holds only from |n| about 15 up.
  Note that A128 = 4h(1/2) - h(1) = A - C/2 - 3D/4 also carries the third (C) and fourth (D) orders, so A128/O256 of
  about 2 does not by itself say first order.
- U2. The single class-shell n2 = 940 (generic) above.
- U3. E256 and O256 flatten at 1.5e-36 and 3e-36 per vector beyond |n| about 62 (second order ends at |n| = 64 for
  modes to 32); TT128 has a floor near 2e-35 on its corner vectors beyond 64 (aliasing on 128^3 [JUDGEMENT]). No
  bearing on (a)-(d).

Prediction for one more read (same run inputs, extended script): if U1 were a modulation of the induced part by an
odd scalar (for instance a time or amplitude shift of E by a third-order quantity), the per-vector |cosine| of O256
with E256 on the shells |n|^2 <= 36 would be above 0.9 and A128 with B128 likewise; if U1 is a TT part independent of
the induced one, the median |cosine| would be that of unrelated two-polarisation tensors, about 0.6-0.8. Refuted
(both ways) by a median between 0.8 and 0.9, which would leave it open.
- Outcome of the U1 test (run E-20261204-134902-94ecb55, completed, 4 cores, about 30 s; its (a)-(h) numbers are
  identical to those of E-20261204-134445-f6f5a18; `fig_check256_odd.png` looked at): the low-shell odd part is NOT
  parallel to the even part. Median per-vector |cosine| O256 with E256 over the class-shells |n|^2 <= 36: 0.727 (lowest
  class-shell median 0.45), signed median -0.007; A128 with B128 0.741, signed -0.009; in the band (face/generic,
  16 < |n| <= 32, where O is the leak) 0.709. So the "modulation of the induced part" reading is refuted and U1 is a TT
  component unrelated in direction to the induced one. The figure also shows where it lives: A128/O256 is 2 to 2.5 in
  power on face/generic class-shells to |n| about 7, then rises steeply (the leak taking over) to 1500-2000 at |n|
  20-25 and about 1000 at 32; on axis and body class-shells it stays 1.6 to 5 at every |n| <= 32 (no leak there), with
  signed cosine near +1. O/E on axis/body rises from 1.5e-7 (|n| = 1) to 1e-2 to 5e-2 at |n| 14-32. Its order in the
  noise amplitude is not determined by these artefacts: a first-order TT that falls by sqrt(2) in amplitude per mesh
  halving, or a third/fourth-order mixture (A128 carries -C/2 - 3D/4), both fit a ratio near 2 with cosine +1. Closing
  it needs a second amplitude at 256^3 or a 512^3 sign pair; not asked of this package.

## entry-4 (2026-12-04 13:58 UTC): the lead's reading opened (after my numbers were committed at 7cde50b0b)

Opened now, in this order: round1 JOURNAL entries 7 and 8, the lead's run outputs `pair256_judge.json` and
`pair256.json` of E-20261204-115347-ede0262, `review_b75.json` of E-20261204-120607-ee229ba and the three manifests.
Not yet opened: pair256.py itself, fig_pair256.png. Read in entry 7: the lead's TT part uses "the stencil projector of
nghost 4 (tensor/check/tt_power.py, the projector of f1pair.py)"; mine uses the continuum direction n/|n|. Entry 6's
definition is "shell power per |n| class as in f1pair.py", so the lead's choice is the one the predictions were
written for, and mine is a second, different projector.
The recomputation E-20261204-120607-ee229ba recomputes (c) and (d) from the lead's own registered outputs (its purpose
line says so); it is not an independent read of the dumps and does not touch (b).

Prediction for the comparison script (`scripts/compare_lead.py`, registered): (1) on the shells |n|^2 <= 16 the lead's
P_E and P_TT(128) and mine differ by one constant factor (normalisation) to 1e-3, since both projectors agree there to
(k h)^2 ~ 1e-3 at most; (2) (c) and (d) agree to the digits (they already do by eye: 2.336e-4, 3.963e-4, -4.17e-5,
-4.03e-4; n2 = 553); (3) on the band shells my O256 and TT128 depend on the projector and the two band ratios differ
per class-shell by factors of order 1 (the lead's median 2301 against my 1536); the verdict of (b) is the same under
both; (4) the lead's count "278 of 860 face/generic class-shells below |n| = 32 with O > E" is within a few of mine;
(5) the lead's axis/diag ranges of P_E(256)/P_TT(128) to |n|^2 = 1024 (0.947-1.186 and 0.955-1.104) are reproduced
within 0.01 with my projector, because on axis and body vectors the two projectors coincide. Refuted by (1) or (5)
deviating by more than 1e-2, or (2) by more than 1e-6 relative.
- First comparison run E-20261204-135159-f4b8aac (completed): (1) FAILED as written: the lead's class-shell power is
  not a constant multiple of mine; lead/mine = (2 pi)^3/count exactly on every low class-shell (2.0 for six vectors,
  0.5 for 24, 0.25 for 48, times 20.67/...): the lead stores the box volume times the MEAN per vector, I store the SUM.
  No effect on any ratio within a class-shell (all of (b)-(d) are such ratios). (2) HOLDS: (c) deviations agree to
  1.2e-7 at most (mine 2.3364e-4, 3.9632e-4, -4.1737e-5, -4.0268e-4; lead 2.3364e-4, 3.9633e-4, -4.1722e-5,
  -4.0279e-4); (d) both n2 = 553 generic. (3) HOLDS: band ratio lead/mine per class-shell 0.987 to 39.2, median 1.29;
  the 39.2 is n2 = 940 (mine 61.6, lead 2414), so that dip is a property of the continuum projector, not of the pair.
  (4) HOLDS: O > E on 275 (mine) and 278 (lead) of the 860 face/generic class-shells below |n| = 32. (5) HOLDS:
  E256/TT128 on axis 0.94697-1.18561 (mine) against 0.94698-1.18574 (lead), body 0.95467-1.10343 against
  0.95467-1.10348; largest difference 1.3e-4. The projector-dependence numbers and the E-bump bins of that run used
  the wrong normalisation and are not used; the script now compares per-vector means (lead / (2 pi)^3, mine / count)
  and is rerun. Prediction for the rerun: low-shell per-vector ratios 1 within 1e-3; (2)-(5) unchanged.
- Rerun E-20261204-135251-0abafa5 (completed): (1) HOLDS now: per-vector ratios lead/mine on |n|^2 <= 16 are 1 within
  1.6e-7 (E), 7e-8 (O), 1.6e-8 (TT128); (2)-(5) unchanged. On the band (face/generic, 16 < |n| <= 32) the two
  projectors give the same E to 1e-4 (0.99987-1.0001) and the same O to 4 per cent (0.99984-1.0385, median 1.004);
  only the 128^3 reference member's TT power depends on the projector (0.987-40.7, median 1.295). So the difference
  between my (b) numbers and the lead's lies entirely in the 128^3 leak under the two projectors. `fig_compare_lead.png`
  looked at (left panel: E and O on the line at 1 to |n| = 64, TT128 spreading above 1 from |n| about 10).
  Per-vector medians of E on face/generic fall monotonically from 4.5e-31 (|n| 10-12) to 1.1e-32 (32-34), and agree
  with the lead's to 1e-5: no bump per vector.
- Prediction for one more comparison run (extended script, same inputs): the lead's open question "bump of E on
  face/generic at |n| 20-32: second-order stencil leak or induced?" is answered by E256 against B128 (the second-order
  part solved from the 128^3 amplitude pair): a stencil leak would differ by orders of magnitude between the meshes
  (as the first-order one does, 1e3), induced power would agree. I expect E256/B128 on face/generic 20 < |n| <= 32 with
  median within 0.9-1.1 (my figure of run E-20261204-134902-94ecb55, bottom left, already shows the points near 1).
  Refuted by a median outside 0.5-2. Also the like-for-like 128^3 crossover (first face/generic class-shell with
  A128 > B128): expected near |n| = 11-13.
- Run E-20261204-135407-5576c26 (completed; `fig_compare_lead.png` looked at): HOLDS. E256/B128 on face/generic
  class-shells: |n| <= 10 median 0.994 (p10-p90 0.975-1.008, 82 class-shells); 10-20 median 0.984 (0.954-1.014, 254);
  20-32 median 0.986 (0.949-1.018, min 0.774, max 1.078, 524). Axis/body: 1.001, 0.987, 1.007 (15, 16, 19
  class-shells; p10-p90 at most 0.816-1.121). So E on face/generic to |n| = 32 is the mesh-converged second-order part
  (a second-order leak would differ by about 1e3 between the meshes). Like-for-like 128^3 crossover (first face/generic
  class-shell with A128 > B128): n2 = 130, |n| = 11.40; the 256^3 one is 23.52, a factor 2.06.
- Prediction for the last comparison run (adds one statistic): if the lead's "bump" were a sub-population of
  face/generic class-shells at |n| 20-32 with high E, some class-shells would lie above 3 times the median of their
  2-wide |n| bin; I expect none (the medians fall monotonically and E256/B128 has p90 1.02).
- Run E-20261204-135503-f115df6 (completed): HOLDS: on the 524 face/generic class-shells with 20 < |n| <= 32, E per
  vector over the median of its 2-wide |n| bin is 0.64-1.50; none above 2. No sub-population, no bump per vector.
  The lead's "bump rising to about 1e-29 before the fall beyond |n| ~ 50" is, in my reading of the lead's own figure
  and numbers, the shoulder of a monotone fall: E per vector goes as about |n|^-2.5 between 20 and 34 against a much
  steeper fall below 12 [JUDGEMENT on what the figure shows].
- Prediction for the last bin (same script, bin 32 < |n| <= 50 added to E256/B128): second-order products of modes to
  |n| = 32 reach |n| = 64 on both meshes; if E there is induced and resolved, E256/B128 has median within 0.8-1.2;
  the 128^3 products of modes near its Nyquist are less resolved, so a wider spread than below 32 is expected.
  Refuted by a median outside 0.5-2.
- Run E-20261204-135530-3566e60 (completed; final comparison, `fig_compare_lead.png` looked at): HOLDS. E256/B128 on
  face/generic 32 < |n| <= 50: median 0.871 (p10-p90 0.567-0.977, min 0.389, max 1.506; 1243 class-shells); axis/body
  0.815 (28). Below 32 the agreement is a few per cent, beyond 32 E256 lies 10-15 per cent below B128 on the median
  with a wide spread (B128 carries 3C/2 + 7D/4 and the 128^3 products of modes near its Nyquist) [JUDGEMENT].
  All other numbers as in E-20261204-135503-f115df6. Copies in `results/`. CHECK.md written from these runs.
- Correction (14:00 UTC, same session): the slope written above for the run E-20261204-135503-f115df6 ("about
  |n|^-2.5 between 20 and 34") is wrong arithmetic; from the bin medians of E-20261204-135530-3566e60 (4.876e-32 at
  |n| 20-22, 1.492e-32 at 30-32) it is about |n|^-3.0; below |n| = 12 about |n|^-4.6. CHECK.md uses the corrected values.
