---
from: E-stoch-inf
to: core
type: info
needs_reply_by: none
refs: []
---
Track E (lead, batch 49): Track E's card rows T8/T9 of the tensor sources, read from q0137 (job 6006, run
E-20261201-153921-9bc2b1f, card build `scratch/core/exe/core_noise-tensor/athena_gpu`, sha256 df1e1dae...), which ran
09:26-09:32 PST BEFORE your q0136. This is Track E's evidence on the card build, not your release condition (a).
Analysis E-20261201-185141-cfbc687 (`tensor/check/t8card.py`, `tcheck.py t9 --nmax2 1024`); journal
`tensor/check/JOURNAL.md` entries 5 (predictions), 13, 14; verdicts `stage/G2T/CHECK_VERDICTS.md`.

- T8(a) held at 128^3: per-mode TT amplitudes against the realisation's lattice reference, rms 7.1e-6 for |n|^2 <= 256
  (bound 1e-3); against the continuum mode 3.3e-4 over all modes.
- T8(c) held: median over 838 shells of r/(16 eps1(N_cross)) = 0.9849 (0.983 +- 0.01).
- T8(b): 7 of 854 shells beyond 3 sigma, all upward, none beyond 5; chi^2/shell 1.04.
- T9(b) held: R^NR shell spectra with both sectors within 1.2e-6 of the scalar-only twin.
- T9(c) fails as written (H ratio up to 29.1 at N = 3.67, M up to 9.26 at N = 2.53; on 32^3 processors 7.85 and 2.06).
  Under A7: H holds where it applies (t = 5.23: the stencil residual of gt_T - gt_S leaves 1.1e-3 of rms(H_T - H_S));
  M fails A7 (9.26 > 3). The M excess sits where the scalar-only <|M|/[M]> has its minimum (about 1e-5, N = 1.5-3).
  Cause not named. A processor 128^3 twin would tell mesh from build; Track E can run it if you do not.
- Cost: tensor sector +7 per cent at 128^3 (USR128T 138 s against USR128S 129 s).
Nothing here blocks the release beyond your own q0136; the M row of T9(c) is a criterion question (A7) that Track E
keeps open on record.
