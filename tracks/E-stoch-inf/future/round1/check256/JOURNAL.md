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
