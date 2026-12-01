# Lead's checks of batch 48 (E-stoch-inf, 2026-12-01): predictions before each run, outcomes after

## LR48 predictions (08:43 PST by commit 997e7667f, before the run; written from the helpers' numbers, which are what is being checked)

Checked from the registered outputs of tensor/check with code the lead wrote this session (`lead_check48.py`), not
with `tcheck.py`, plus one rerun of the helper's own tool:
- LR48-1 (T7, bytes after the restart): every dump, `.modes` and `.tmodes` that T7r (run E-20261201-152201-cdf4de7)
  wrote is byte-identical to the file of the same name in SB (E-20261201-150610-66f7645); every data line of
  `sr.sf.hst`, `sr.sf.con.hst`, `sr.sf.tens.hst` of T7r equals SB's line with the same cycle. Helper: 78 of 78 files,
  133 of 133 lines each. Refuted by one differing file or line.
- LR48-2 (T9(c) on processors, from the constraint records alone): with U32T and U32S of E-20261201-153133-f431df9
  matched by cycle, the maximum after N = 0.5 of <|H|/[H]>_T / <|H|/[H]>_S is 7.85 +- 0.05 near N = 6.0 and of
  <|M|/[M]>_T / <|M|/[M]>_S is 2.06 +- 0.02 near N = 0.9 (helper's numbers). Refuted outside.
- LR48-3 (T2, rerun of the helper's `tcheck.py lin` on L3/L3b of E-20261201-150553-0707bfd): e(0.25) = 5.44e-5 and
  e(0.125) = 3.65e-6 at the last dump (ratio 14.9) to three digits (the reader is deterministic). Refuted by any
  other digit.

## LR48 outcomes (08:45 PST; run E-20261201-164343-354fb19, figure `fig_lead_t9c.png` looked at)

- LR48-1 HOLDS: 78 of 78 dumps, `.modes`, `.tmodes` of T7r byte-identical to SB's; 133 of 133 lines of each of
  `sr.sf.hst`, `sr.sf.con.hst`, `sr.sf.tens.hst` identical by cycle.
- LR48-2 HOLDS: from the records alone (214 matched records), max <|H|/[H]>_T/<|H|/[H]>_S after N = 0.5 is 7.853 at
  N = 5.999; max <|M|/[M]> ratio 2.056 at N = 0.878. The figure shows the H excess as one bump between N = 5 and 7.5
  and the M excess at N = 0.5-1.6, both returning to 1.000 elsewhere: T9(c)'s factor 1.5 fails as written, as the
  helper and core found.
- LR48-3 HOLDS: `tcheck.py lin` rerun gives e_lat at the end 5.4375e-5 (L3) and 3.6471e-6 (L3b), ratio 14.91, max
  5.913e-5; against the continuum 3.206e-4; T10 z = +0.844. Identical to the helper's digits.
