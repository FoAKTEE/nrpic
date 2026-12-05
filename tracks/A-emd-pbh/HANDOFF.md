# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 77 (wave 3), 2026-12-05 ~08:45 PST (clock times from `date`).

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d) and is NOT asked for (0089 item 4). State in stage/G2/OPEN.md: (a) NOT met (inner leg),
(b) MET AS WRITTEN, (c) NOT JUDGED (fresh reader done, its findings answered; P2C-a entered), (d) NOT met (0.514).

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh` (on anta).
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue show q0183 | grep '"state"'; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`
Then look for orch's answers to outbox 20261205T162503Z (continuum reference A) and 20261205T163137Z (P2C-a continuation).

Files to read first: `STATUS.md`; `stage/G2/OPEN.md` (sections "Latenesses against the references" and "Condition (c):
what the fresh reader confirmed"); `periodic_threshold/JOURNAL.md` from "2026-12-05 08:11 PST" to the end; review
section 28; `stage/G2/fresh_reader/README.md` (section "Report" = the fresh reader's report).

## What batch 77 established (runs closed, figures looked at)

- The fresh reader's report is placed as section "Report" of stage/G2/fresh_reader/README.md: REPORT.md was refused by
  the Write tool of the helper AND of the lead (no work-around used); orch is told (outbox 20261205T162503Z ...p0k).
- Continuum (A-20261205-161711-036e9f1, continuum_ref.py, fig_continuum_ref.png): 1.4763 rho_m (peak) and 1.4695 (cell
  centre r = 0.271) BOTH remove the box mean of psi_N (cosmo/ic/make_field.py:38-39 zeroes k = 0; 117-119 forms the
  particle densities from it). 1.4695 = 1 + id.json delta_N_max + 2 max_abs_psiN to 1e-9. Without the removal: 1.4800
  and 1.4732. Lead names A = 1.4763 (crunch 48.36-49.05) [JUDGEMENT; second reader asked]; until then every lateness
  against the continuum is the BRACKET over A and B (B crunch 50.63-51.36): P0L 40.1-57.1, P0K 44.6-55.4, P0C 45.0-56.1,
  P0S 30.8-41.3, P2p 0.0-11.9 per cent.
- q0175 = P0K (A-20261204-062923-b2aaa21) closed and read (A-20261205-161116-f2ce0d8, A-20261205-161846-7176a08): P0K
  (cic, core-v0.13) equals P0L (cic, core-v0.6) to 3e-13 at every P0L snapshot; first J <= 0 in (85.0, 87.5], probe tau
  (74.25, 75.18]. PK1 FAILED as written, refuted in favour of the cloud (P0C's lead over P0L is the cubic cloud's).
- Withdrawn (0089 item 4): the split of the lateness into "initial data"/"evolution" points; "the sawtooth carries
  about 13 points". The own-slice reference is named (the r0 = 0.30 shell, 56.83 for P0) with a bracket over the two
  central elements (OPEN.md table).
- Smoke test of P2C-a (A-20261205-162138-0300b77, core/tracks-acf athena_cpu, 4 cores): SC1 holds (no refusal); the pcs
  surplus scales with the particle count; per cycle on one core K1 101.8, C1 108.9, K8 127.2, C8 215.2 s: pcs/cic 1.69
  at 8 ppc (SC2 holds), 1.07 at 1 ppc (SC2's card clause FAILED: the card ratio at 1 ppc is 1.7). q0183 reaches t ~ 16-69
  in its job [ESTIMATE, card 0.46-1.8 s per cycle]. 18 GB of disk (DISK.md corrected).

## Card runs of A (shared queue)

| queue | label | what | prediction | reader when it ends |
|---|---|---|---|---|
| q0183 | a-p2c-8ppc-pcs | P2C-a: P2p's 8-ppc data (A-20261201-172832-0d02a5e/P2p_mu0.3) on core/tracks-acf athena_gpu with inputs/peak_leak_pcs.athinput (pcs, uniform spread, deposit_ppc 2), tlim 92.5, snapshots every 2.5, restart every 5; list lists/spread_p2c.list; ONE job, wall 1 h, athena -t 00:56:00, priority 2. WAITING at 08:59 PST (five jobs of the account in Slurm). Reaches t ~ 16-69 [ESTIMATE]; cut before its crossing unless the card cost is at the low end | PC1 (crossing in code (52.5, 62.5] if resolution; refuted at or after 80) is judged only if the job reaches ~62.5; PC2 (min J at t = 10, 20, 30 below P2p's by 0-35 per cent; refuted above by >5 or below by >50) can (periodic_threshold JOURNAL 2026-12-05 08:21, 08:31) | `nrpic-run finish <its run id>`; `a2_invariant.py --run <dir>/P2C --out ... --n 128 --label P2C-a`; compare with P2p's reader A-20261202-200859-69ca8b4/a2x.json at equal code time (same 128 lattice); P0C's a2x (n 64) only for the crossing bracket |

If q0183 is preempted, the dispatcher retries it at most twice; then `nrpic-queue retry q0183` once (inside 0089 item 4)
or mark it done with the reason. Continuation of P2C-a ONLY after orch approves (outbox 20261205T163137Z): from its last
restart file `<run dir>/P2C/rst/peak.*.rst` on the SAME executable (never across builds), as single jobs or one chain
with --keep-rst 3. The deposit_ppc = 16 variant is not entered before P2C-a is read. No chain of A is running.

## Processor runs

None running after this session; the smoke test A-20261205-162138-0300b77 is closed (234 files, 18 GB). Closed this session: A-20261205-161116-f2ce0d8, A-20261205-161711-036e9f1,
A-20261205-161846-7176a08 (1 core each).

## Next, in order

1. q0183 when it ends: close, read (PC2; PC1 only if it reached its crossing), journal outcome, OPEN.md (c).
2. orch's answers: continuum reference A (if accepted, quote A alone; else keep the bracket) and the P2C-a continuation.
3. (a) inner leg: the smooth-profile bracket pair (0056 item 3; ~1.0 card-hours left), not built.
4. (d): an 8-ppc triaxial member (RISKS 79, 84) only after P2C-a: the pcs surplus at 8 ppc makes it ~4x P2p's cost.
5. Regenerate stage/G2/STAGE_REPORT.md (last in batch 64) with nrpic-stage collect/verify/report before the second
   review is asked for.
6. Delta (0088 item 5): periodic_threshold/lists/delta_spherical_ppc.list is A's first production step there, after the
   port tests; its pcs members at 8+ ppc must be re-costed with the smoke test's surplus before anything is entered.

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | P0K read; continuum_ref.py; P2C-a entered (q0183); spread_partial.py takes --s-name | P2C-a; its continuation if approved |
| `stage/G2/fresh_reader/` | finished (batch 76); report placed in its README (batch 77) | nothing |
| `threshold_ball/` | entry 24 | smooth-profile bracket pair (approved, not built) |
| `stage/G2/derivation_check/` | finished | c_sph in the global J (RISKS 74) |
| `DISK.md` | batch-77 line (+26.7 GB: q0175 8.7, smoke 18) | nothing deleted |

## Traps

- REPORT.md cannot be written by any agent session's Write tool here (decision 0012): place report texts in a README
  section and say so; never work around the guard through the shell.
- A member is never continued across builds (RISKS 81). P0K showed v0.6 and v0.13 agree to 3e-13 on the cic deck; that
  says nothing of pcs decks or other builds.
- pcs at 8 ppc costs ~4.5x cic per cycle (smoke test): size every pcs or shape-spread member at 8+ ppc from it.
- The continuum density at the PEAK is 1.4763; id.json's maxima are mesh values at r = 0.271 (no cell centre on the peak).
- Waiting on a background process with `pgrep -f <pattern>` matches the waiting shell itself; wait on a file.
- Journal entry times: run `date` FIRST and write what it prints.
- Never edit a script while a registered run executes it; nrpic-run refuses to start when the package is not committed.
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`.

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
Failed criteria and predictions on record: OPEN.md last section and the journals (batch 77: PK1, CR2's 1e-6 clause).
