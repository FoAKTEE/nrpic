# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-02 ~15:05Z, batch 64, session core-lead-64): release core-v0.12 is the newest on main; no
release and no source change in this session. Owner core, branch `core/nrpic`, worktree
`/data/haiyangw/nrpic/wt/core`. Other core slots this batch: slot 5 `core/kick-family` (further kick
members), slot 7 `core/kick-order2b` (candidate core-v0.13), slot 6 `core/tracks-acf` (candidate): not
touched. Gate G2 of core NOT met (`stage/G2/OPEN.md`).

## Done in this session (JOURNAL.md, batch-64 entries; every number has its run id there)
1. Merged `origin/core/tt-second-order`; 30/30 unit checks on the merged tree (core-20261202-141530-f0cdc55).
2. Flat-potential defect (Track E F8): CAUSE = fused multiply-add in `SfPotentialEval`'s table derivative
   (no-contraction build `scratch/core/build_b64_nofma` clean); FAULT = table lookup with NaN phi_b from the
   host lockstep (`NoiseBackground`), invisible to the guard; all releases since v0.7 have it; Track E's
   analytic decks untouched. Scripts `analysis/flat_defect/` (run_flat.sh, run_fd9.sh, readers).
   NEXT_SOURCE item 16 holds the change and its tests.
3. F4-K (`analysis/f4_residual/`): the consistent kick removes box S's momentum residual while the shells
   enter, not at t = 3; answered to E.
4. FF (`analysis/filter_faces/`): the source filter is not conservative at level faces; answered to A;
   NEXT_SOURCE item 17.
5. NEXT_SOURCE.md: "ONE ORDER after batch 64" at the top; corrections under items 0 and 14.
6. Posts: E (defect, workaround, F4), A (filter), C (mass record, OS entry after q0163), orch; acks 54-59.

## Run next
1. q0156 (core-k2-card) when it has run: `nrpic-run finish <run id>`, judge K1-K5 with the scripts of
   `JOURNAL-kick-order2.md` entry 16 (`analysis/kick_order2/k2b_card.py`), figures looked at; every clause
   holds -> release core-v0.13 (RELEASE-v0.13.md on the branch); a clause fails -> HELD FOR RULING at the top
   of RELEASE-v0.13.md and first in the report.
2. q0163 (core-acf-card): judge with `acf_card.py` (journal of tracks-acf); then enter the OS run with the
   mass record (NEXT_SOURCE row 6; prediction first; 0.2 card-hours, priority 2 per decision 0073 item 3).
3. q0160 (core-c2-os4): as the batch-60 handoff said (extend `analysis/c2_os/c2_read.py`).
4. Source (Fable): NEXT_SOURCE row 2 (refuse cic + shape on core/tracks-acf), then item 16 (defect), 17.
5. If the FD-9 runs core-20261202-142340-704889d / -142402-83d4fe9 are still open: `nrpic-run finish` them
   and rerun `analysis/flat_defect/fd9_read.py` (their f4R case passes the kink after t = 2.8).

## Traps
- A fresh start refuses a key on the command line that the deck lacks (v_offset, noise_kick_consistent):
  put it into a copy of the deck (the scripts of this session do).
- Do not edit a run script while a run uses it: bash reads scripts as it goes (three runs of this session
  report exit 2 after all their cases had ended).
- `nrpic-run finish` on a run whose script failed late still says "completed" if the wrapper exited 0;
  read rc.txt per case.
- The 2:1 rule cascades (batch 60); regrids of the OS deck fall at cycles 9, 17, 25, ...
- Journal headings from `date -u` at the moment of writing.
