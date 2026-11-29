# HANDOFF of B-emd-gw

Written for a reader with no memory of the last session (lead of batch 45, wave 3, 2026-11-29
00:46 to about 01:10 PST). Rewritten every session.

State in three lines: G0, G1, G2 signed. The G3 scope was reviewed independently (do not queue as
written, decision 0054 item 5); the lead checked the review's blocking findings with numbers of
its own and amended the scope (scope/SCOPE_G3.md section 13, A1-A10); step 1 of the amended order
is queued (four card entries, one particle per cell). No G3 number exists yet.
Owner: B-emd-gw, branch `track/B-emd-gw`, worktree `/data/haiyangw/nrpic/wt/B-emd-gw`.
Run next: `cd /data/haiyangw/nrpic/wt/B-emd-gw && git merge --no-edit main && harness/bin/nrpic-ctx inbox && git status --short && harness/bin/nrpic-queue list | grep B-emd-gw && harness/bin/nrpic-run status | grep -E "running|submitted"`

Files to read first: `STATUS.md`; `scope/SCOPE_G3.md` section 13 (A1 estimator, A2 shift leg and
what can be claimed after a = 50, A3 Newtonian references, A10 order); `g3/scope_check/JOURNAL.md`
(predictions and outcomes K1-K5, L0); `stage/REVIEW-wave3.md` section "Batch 45";
`g3/scope_review/SCOPE_REVIEW.md` (the review).

`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## Queued and running at the end of the session

| What | How it is read |
|---|---|
| q0118 S-a: 0.028, 128^3, 1 ppc, Gamma driver from t = 0, eta 1 (data B-20261123-014850-7b7d986) | when `nrpic-queue status` says done: `nrpic-run finish <run id>`; survival (a >= 66, scope A2); then R_rel(eta 1) in the exact band with S-b's partner gd1 (B-20261124-210431-6bf48af): adapt `g3/scope_check/scripts/exact_rrel.py` (DIRS, epochs; dumps by header time) |
| q0119 S-c: 0.028, eta 2 | same; R_rel(eta 2) with S-b |
| q0120 S-b: 0.014, eta 2 (data B-20261121-211707-d795743) | survival to t = 21.916; band ratio against gd1 at the same a |
| q0121 L1': 0.014, volume lapse, eta 1, 1 ppc | item 7 L2 (R_l within 0.98-1.02 at a <= 49; refuted above 5 per cent) and L3 against gd1, exact band |
| B-20261129-084952-09bf2f4 analyze.py --gw newton_s028 (one core, local, started 00:49 PST) | `tail $S/B-20261129-084952-09bf2f4/run.log`; if run.log has `# exit=`: `nrpic-run finish`; it is the box energy measure (all k), not the band; compare its Omega_qs with newton_s014 at equal stage (sigma1 a) as a side reading only |
| B-20261128-030420-33ccdca initial data 256^3, 8 ppc (one core, since 2026-11-28 03:04 UTC, 30-55 h) | `tail $S/B-20261128-030420-33ccdca/run.log`; finish; I1-I4 (population/JOURNAL 2026-11-27 19:02); then M8 (step 3) |

Card-hours this session: 0 (step 1 is about 0.8-1.2 card-h).

## What is established this session (registered; numbers with their runs)

- B1: the files' band form is c_f a q times the band power, q = 1.10-1.43 (B-20261129-085431-
  cd54fdf). G3 uses the exact per-mode band power. R_rel (exact, 1 ppc) = -0.003, +0.026, -0.025,
  +0.179, +0.023 at a = 16, 25, 32, 49, 66; R_s (exact corrected) = 0.983, 0.947, 0.768, 0.591 at
  a = 49, 64, 100, 132 (B-20261129-085800-8eb4cc6).
- B2: coordinate-time shift bracket (exact) +0.006, +0.020, +0.049, +0.268, +0.577 (same run).
- B3: Newtonian pair in the band: |R_rel^N| <= 0.012 at a = 4-66 (B-20261129-085401-c5c3943);
  constant-source linear transient from conformally flat data +0.158 at a = 16 (own ODE).
- L0 holds; L0b (ii) refuted, indicative (B-20261129-085851-76a4214).

## Decisions pending

- orch: a look at scope section 13 before step 2; whether 0054 item 5 covers the lapse leg at
  1 ppc (q0121) (outbox 20261129T090313Z).
- Step 0 (processors, do next, no card): RE-R reader test (synthetic pair through the exact
  reader, R_rel = 0 to 1e-12); band TT power of the GR members at t = 0 and a <= 4 (N6);
  R_rel^{N,wave} (drive the matter-era tensor equation per mode with the Newtonian source of both
  members; `population/scripts/analyze.py` TTBox.source gives F = a S^TT; Green's function
  j1(x)/x, y1(x)/x, start h = h' = 0 at tau0 = 2; check_b123.py hlin_exact is the constant-source
  case); 0.028 initial data at 128^3, 8 ppc (`population/scripts/run_gr_ic.sh 128 8 --nc 3.2
  --sigma1 0.028 --seed 1 --ppc 2 --outer 36`, one core, start with setsid).

Traps:
- Clock: read `date` before writing a journal time; this session first labelled two entries
  later than the clock and corrected them (commit times are the record).
- Local runs die with the session that started them: start long ones with `setsid nohup
  harness/bin/nrpic-run submit ... &`.
- Pick dumps by the time in their header; dumps sit at t = 0.25 n + 0.008 in the 1 ppc members.
- History rows (`pop.nrpic.hst`, `pop.cstat.hst`) are every 0.5 in t: judge an end time by the
  last dump or the log, not the last history row.
- Production card runs need `--preregistered tracks/B-emd-gw/scope/SCOPE_G3.md#13`.
- Card runs only via `harness/bin/nrpic-queue add`; at most 6 cores.
