# Disk of the source item kick-family (core, batch 64, 2026-12-02)

Reading: `ionice -c3 nice du -sk`, registered run core-20261202-154819-aa4a83f (its
`du.txt`; directories of other sessions that the pattern caught are left out here).
Nothing was deleted. This file covers this session only; core's `tracks/core/DISK.md` is
the lead's.

| GB | directory under `scratch/core/` | what | state |
|---|---|---|---|
| 7.83 | `core-20261202-143746-4c5ce3a` | byte regression, 75 items, both executables | reproducible in 8 min on 2 cores; superseded by the next regression of the candidate |
| 3.73 | `core-20261202-143755-7f102e0` | member tests: 35 cases at 32^3 (pairs, scalar pairs with a dump at every cycle, tensor pairs, restart, eight MeshBlocks) | read by -145435-eda3476 and -145549-d16bdbc; the processor side of the card check q0167 needs B_<m>_P, B_<m>_M, N_P, N_M of it: KEEP until q0167 is judged |
| 1.37 | `core-20261202-145912-f78b2e5` | rounding realisations of the card check (12 cases) | KEEP until q0167 is judged |
| 0.65 | `core-20261202-145049-17903c3` | delta-N members, list A (14 members, 5 dumps each, no restart files) | read by -154003-54cead8; keep while Track E checks the bracket |
| 0.39 | `exe/core_kick-family` | executables, READY, examples | keep |
| 0.18 | `core-20261202-145428-82d4173` | delta-N members, list B (4 members) | as list A |
| 0.18 | `tmp/kf_smoke` | unregistered smoke runs of the four members (no number used) | superseded |
| 0.08 | `core-20261202-145707-d49ebac` | U1b (a quarter of the step) | superseded once read (done) |
| 0.02 | the other ten run directories of this item | readings, prediction, example deck, card reader test, this reading | small |
| 0.003 | `tmp/E_snapshot_0069a815a` | `git archive` of Track E's reader modules at 0069a815a | needed to rerun `kf_dn_read.py` |

In the worktree (not in git): `.work/build_cpu_kf` 1.16 GB, `.work/build_gpu_kf` 0.31 GB.
Total written by this item: about 14.4 GB under `scratch/core/`, 1.5 GB of build trees.
No chain, no restart-file series (the only restart files are two per restart test, 0.06 GB).
The card entry q0167 will write about 0.55 GB (six labels, 13 dumps of 7.1 MB each).
