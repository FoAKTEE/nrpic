# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-02 ~20:00 PST, batch 72, session core-lead-72, the release session of core-v0.13):
**release core-v0.13 is HELD FOR RULING** (`tracks/core/RELEASE-v0.13.md`, first line). Releases on main:
core-v0.10, v0.11, v0.12 (newest, executables `.work/build_{cpu,gpu}_v12`). Owner core, branch `core/nrpic`,
worktree `/data/haiyangw/nrpic/wt/core`. core/nrpic = v0.12 source + Python of `core/tt2-ensemble` (merged at
40d18302). Gate G2 of core NOT met (`stage/G2/OPEN.md`).

## What happened (JOURNAL.md, batch-72 entries; every number has its run id there)
1. The five card checks were judged AS WRITTEN in their slot worktrees (s7 kick-order2 q0156, s6 tracks-acf
   q0163, s5 kick-family q0167, s8 defects q0168, s3 noise-draws q0171); each failed at least one clause;
   outcomes appended to each branch's journal and pushed. Table: RELEASE-v0.13.md section 1.
2. Yardsticks for the ruling (core-20261203-031118-69b2ad0): q0163's and q0168's failed K1 sit at the
   processors' own rounding (D1, D2 of the journal). Section 2 of the release file.
3. Merged only `origin/core/tt2-ensemble` (no card check, holds); unit tests 30/30 and 56/56.
4. Candidate (tip of core/noise-draws, 9dfa9eadd) tested while held: threaded and MPI builds in
   `scratch/core/tmp/trial_v013/.work/` (a clone in scratch; NOT a worktree), CT1-CT5 run
   core-20261203-032038-4260563 (outcomes in RELEASE-v0.13.md section 4a and the journal).
5. Texts: CHANGELOG section core-v0.13 (marked held), `interfaces/kick_second_order.md` (8.8 corrected per
   Track E's family_check items a-e; file now on core/nrpic), `interfaces/noise_draws.md` (paper B's
   prescription), `scratch/core/exe/core_kick-family/READY` corrected (old copy READY.batch64),
   `analysis/release_v13/READY.draft`, NEXT_SOURCE order after batch 72, DISK.md. Posts to E, A, C, orch.

## Run next
1. Wait for the orchestrator's ruling on the five branches. If it lets them in: follow RELEASE-v0.13.md
   section 5 exactly (merge `origin/core/noise-draws`; keep core/nrpic's RELEASE-v0.13.md,
   kick_second_order.md, noise_draws.md on add/add conflicts; check `git diff 9dfa9eadd <merge> --
   athenak/src` is empty; publish `scratch/core/exe/core_nrpic_v13/` from core_noise-draws' athena_cpu,
   athena_gpu and the two builds of trial_v013, with COMMIT, SHA256SUMS and READY.draft made final; first
   line of RELEASE-v0.13.md to RELEASED with the ruling's number). If the ruling restates clauses, judge the
   restated clauses with the existing card runs and realisations (DISK.md lists what to keep).
2. NEXT_SOURCE.md, order after batch 72: conservative filter at level faces first.
3. The OS run with the mass record (NEXT_SOURCE item 8) only after the ruling on core/tracks-acf.

## Traps
- A slot branch already merged main in this session (s3, s5, s6, s7, s8); its later merge into core/nrpic
  brings main's commits with it (harmless; core/nrpic merged main too).
- `acf_card.py judge` writes `acf_card.json` INTO the card directory; this session judged through a
  directory of links in the run directory so that the closed run was not written. Do the same.
- `acf_card.py` counts the warning twice (the log and its `athena.log` link): K4 is judged by hand.
- `nrpic-run finish` of q0168 says "failed (exit 3)": the batch's last cases stop by design (k4, k5).
- A fresh start refuses a key on the command line that the deck lacks.
- Journal headings from `date` at the moment of writing.
