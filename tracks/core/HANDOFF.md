# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-02 ~10:20Z, batch 60, session core-lead-60): release core-v0.12 is on main
(decision 0070) and its release processor build now has its byte comparison (V12, 75/75). No new
AthenaK source in this session. Gate G2 of core is NOT met (`stage/G2/OPEN.md`, first section of
batch 60). Owner: core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`. Other core
sessions: slot 7 on `core/kick-order2`/`core/kick-order2b` (the consistent-kick option, its card
check and RELEASE-v0.13 draft) and slot 8 on `core/tt-second-order`: not touched.

## Done in this session (journal `JOURNAL.md`, batch 60 entries from 09:20Z)

1. **V12** core-20261202-091951-b9ae5d5 (figure -093227-c08dcb0): `.work/build_cpu_v12` writes the
   bytes of `core_nrpic_v12/athena_cpu` on 75/75 items; line in `RELEASE-v0.12.md`.
2. **G2 item C2**: the refused 1632 MeshBlocks of h7 are the 2:1 rule of `MeshBlockTree::Refine`
   (`analysis/c2_os/blocks_model2.py`); processor run P-h7 core-20261202-092550-28f41f3 gives
   288, 344, 400, 1632 at cycles 0, 9, 17, 25 and 1632 to cycle 36. h7 re-entered: **q0160**
   (label core-c2-os4, priority 2, block limit 2000, 0.8 card-hours asked, card build v09 like its
   partners; prediction C2-OS4, amended before queueing). h8 needs ~3816 blocks (~125 GB): no
   single card; OPEN.md proposes a ruling (two-member mesh leg at the horizon) or two cards.
3. **Track E request 2** (MF-SC, core-20261202-093236-9b5bec9, reader -100055-fea4242): both
   multi-field paths self-converge at fourth order in every field (At_ij and Pi too); their
   difference is at a rounding floor; posted. Inbox 53 (U32TO) answered by pointing to the
   derivation on `core/kick-order2` (run core-20261202-055055-1fc89ba).
4. **Track C question 4** (FQ, core-20261202-100149-059158f, readers -101123-92be09a,
   -101143-16ad482): round-sphere integrals depend on ntheta, not lmax; ntheta 65 moves C's
   zero-expansion area mass 1.0005 -> 1.0070; oversample, do not smooth; posted.
5. **Track A item 14**: change (leaf weights = integrals of the cloud shape S, degree nb-2) and
   cost (fewer atomic adds than today per particle) posted; NEXT_SOURCE item 14 revised.
6. **NEXT_SOURCE.md**: one ordered table at the top (owner, place, test, size per item).
7. **DISK.md**: reading core-20261202-101210-ce3d847 (2.25 TB; 66 GB since batch 52; thinning of
   ended chains frees 0.30 TB; superseded regressions 47.6 GB). Nothing deleted.

## Run next

1. q0160 when it has run: `nrpic-run finish <run id>`, then extend `analysis/c2_os/c2_read.py`
   for job 4 (h7 against n26 and l7: C2f; blocks and card-hours: C2g') and read it; then post the
   mesh-leg ruling request to orch (OPEN.md item 1).
2. Row 4 (a): drift-rate reading of the existing fates (no card, 1 h); C6: verify with rerun.
3. Row 3: merge `core/oblate` (1.5 h processors), then M/4 and M/8 on the merged card build.
4. When slot 7 reports its card check: merge `core/kick-order2b` as release core-v0.13 (its
   RELEASE-v0.13.md), with the V-type comparison owed afterwards.

## Files to read first

`STATUS.md`; `stage/G2/OPEN.md` first section; `NEXT_SOURCE.md` top table; batch-60 entries of
`JOURNAL.md`.

## Traps

- **The 2:1 rule cascades**: a radius rule whose ball reaches past the half-width of the next
  coarser region refines every coarser neighbour out to level 1 (`blocks_model2.py` models it).
- **Regrids of the OS deck fall at cycles 9, 17, 25, ...** (refinement_interval 8); the card log's
  last "cycle=" line before a fatal regrid is not the regrid's cycle.
- **Dumps at different steps fall at different times** (first cycle past dump_dt): for a
  step-convergence test set dump_dt to a multiple of the coarse step less a little.
- **grep for "failed" in an nrpic-run log matches its hand-written-manifest note**; wait for
  "^finished".
- **Journal headings**: take them from `date -u` at the moment of writing (three headings of this
  session were first written by estimate and corrected).
