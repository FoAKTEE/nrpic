# Lead's checks of batch 48 (E-stoch-inf, 2026-12-01): predictions before each run, outcomes after

## LR48 predictions (08:50 PST, before run; written from the helpers' numbers, which are what is being checked)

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
