# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-02 ~20:35 PST, batch 73, session core-lead-73, the second release session of core-v0.13):
**release core-v0.13 is RELEASED** (`tracks/core/RELEASE-v0.13.md`, first line). Releases on main before it:
core-v0.10, v0.11, v0.12. Owner core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`. core/nrpic =
release core-v0.12 + core/tracks-acf, core/defects, core/kick-order2, core/kick-family, core/tt2-ensemble,
core/noise-draws (merge 7644b0ed3; athenak/src tree 08f070fa). Executables: `scratch/core/exe/core_nrpic_v13/`
(READY, COMMIT, SHA256SUMS). Gate G2 of core NOT met (`stage/G2/OPEN.md`).

## What happened (JOURNAL.md, batch-73 entries; every number has its run id there)
1. Decision 0083 item 3, the yardstick: a processor build of the candidate with `-ffp-contract=off` (the only
   differing flag) ran the processor members of the three card lists with failed parts; the branches' judging
   scripts ran with it in the card's place. All 15 failed parts hold (D <= 10 Y; D/Y 0.05 to 4.90). Runs
   core-20261203-035226-e541001 (members), -035235-bc6f28b (Y0: the twins are the candidate's build byte for
   byte), -041639-d8181bb (judge, table, figure), -041932-fe4cad2 (maxima at cycle 0).
2. Item 2 (q0163, q0168 restated against two realisations) and item 4: all five branches in. Section 5 of the
   release file followed exactly: `git merge origin/core/noise-draws`, core/nrpic's RELEASE-v0.13.md,
   kick_second_order.md, noise_draws.md kept; empty athenak/src diff against 9dfa9eadd; published.
3. Texts: RELEASE-v0.13.md, CHANGELOG section core-v0.13 final, interface texts in released form, READY final,
   DISK.md (batch 73), NEXT_SOURCE row 8. Posts to E, A, C, orch (outbox 20261203T042409Z).
4. Card entry q0173: the Oppenheimer-Snyder collapse with the mass record (decision 0073 item 3), priority 2,
   released card executable, deck/list `tracks/core/analysis/release_v13/os_mass.{athinput,list}`.

## Run next
1. When q0173 ends: `nrpic-run finish` its run, read `os_mass/os.adm_mass.txt` against prediction OS-M (journal,
   batch 73: (a) t = 0 equal to the smoke test core-20261203-035647-007c136 to 1e-12; (b) r = 100 unchanged to 1e-6
   before t = 60, r = 50 unchanged before t = 30, width of the gauge front's passage measured; (c) within 1e-3 of the
   known mass outside the passage; (d) m_out = 0; (e) 0.1 to 0.3 card-hours), with a registered reader and a figure;
   post the outcome to C-sidm (scope item S9).
2. NEXT_SOURCE.md, order after batch 72: the conservative filter at level faces first.
3. Decision 0083 item 5 for every future card check: prepare two yardsticks before the card run (two step
   realisations and a processor build without contraction, `CMAKE_EXTRA="-DCMAKE_CXX_FLAGS=-ffp-contract=off"`), with
   an absolute floor for quantities at the rounding floor.

## Traps
- `scripts/build_cpu.sh` with `CMAKE_EXTRA="-DCMAKE_CXX_FLAGS=-ffp-contract=off -DCMAKE_VERBOSE_MAKEFILE=ON"` puts every
  compile line into build.log (that is how the flag was checked).
- A fresh start refuses a key on the command line that the deck lacks: the OS deck carries the adm_mass keys itself.
- The OS mesh ends at |x| = 155 M: spheres beyond ~140 M do not fit.
- `nd_card.py` exits 1 when a clause fails as written; `judge_yardstick.sh` continues past it.
- The slot worktrees (core-s3, s5, s7) hold the judged branch heads; nothing of this session was written there.
- Journal headings from `date` at the moment of writing.
