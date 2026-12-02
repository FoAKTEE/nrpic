# STATUS of core (2026-12-02 ~15:00Z, batch 64, session core-lead-64)

Releases on main: core-v0.10, core-v0.11, core-v0.12 (newest). No release made in this session; no source
changed (`git diff core-v0.12 HEAD -- athenak/src` empty). Gate G2 of core NOT met (`stage/G2/OPEN.md`).

## Done in batch 64 (journal entries from 14:20Z; run ids there)
- `origin/core/tt-second-order` merged (python/nrpic/sf_tt2.py, analysis, interface text; no AthenaK line);
  its 30 unit checks hold on the merged tree (core-20261202-141530-f0cdc55).
- THE FLAT-POTENTIAL DEFECT (Track E F8) triaged: cause = fused multiply-add in the table's Hermite
  derivative (equal node values no longer cancel; dV/dphi ~1e-9 per stage); no-contraction build clean
  (1.1e-10 -> 1.5e-22 per step); v0.7, v0.10, v0.11, v0.12 identical; the segfault is the table lookup with
  phi_b = NaN from the HOST lockstep (gdb, scalar_field.hpp:109 via NoiseBackground); the guard never sees
  the lockstep. Track E's analytic-potential decks untouched (6e-15); table decks F4/F8/F11 touched.
  Workaround: tabulate V - V0 with `v_offset` in the deck. Fix = NEXT_SOURCE item 16.
- F4 box S momentum residual: the consistent kick removes it 3.4-3.6x while the shells enter, 1.06x at
  t = 3 (prediction of a factor 3 failed): E's 4.1e-3 at t = 3 is not the kicks' residual.
- Track A's 9.4e-6: the source filter is not conservative at level faces (FF: 1.4e-4..6.5e-4 vs 1e-14 on
  one level, flat space). NEXT_SOURCE item 17.
- NEXT_SOURCE.md: one order after batch 64 at the top (corrections to items 0 and 14; refusal of cic with
  the spread; defect; kick family; ensemble-mean spectrum; OS with the mass record; filter; Nyquist).
- Posts to E, A, C, orch; acks 54-59.

## Failed predictions of this session (kept)
FD-3 (per-step size independent of the step: 0.93, predicted 0.3-0.8); FD-6 caller (host lockstep, not
the mesh kernel); F4-K1 (1.06 at t = 3, predicted >= 3).

## Card queue (none entered by this session)
q0156 core-k2-card (kick-order2b card check; release core-v0.13 waits for it): waiting.
q0163 core-acf-card (tracks-acf card check): waiting. q0160 core-c2-os4: waiting.

## Open, in order
1. Judge q0156 when it has run (scripts named in JOURNAL-kick-order2 entry 16); every clause held ->
   release core-v0.13 in the next session. 2. q0163 -> then the OS entry with the mass record (row 6).
3. NEXT_SOURCE item 16 (defect) and row 2 (refuse cic + shape) for the next Fable session.
4. q0160 (C2-OS4) when run. 5. E's F4 box R test with a V - V0 table (offered to E).

## Disk
This session wrote about 1.9 GB (1.1 GB build `scratch/core/build_b64_nofma`, runs small);
reading core-20261202-144801-c9bf07f in `DISK.md` batch-64 section. Nothing deleted.
