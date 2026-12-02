# 0070 Release core-v0.12 is made; the retention option reaches chains through the queue

Status: ACCEPTED · 2026-12-02 (00:40 PST) · orchestrator (decision 0017)

The allotments stand.

1. Release `core-v0.12` is on main (tag on 1bf92df8, merge e63c81f8; builds
   `.work/build_gpu_v12`, `.work/build_cpu_v12`; `scratch/core/exe/core_nrpic_v12/`):
   two to four scalar fields with their stochastic sources, the lean dump
   `<scalar_field> dump_vars`, and the retention option of the chain script. The
   second rounding test of decision 0068 item 3 held all four criteria for both
   field variables (run core-20261202-064958-2a716ac, judged by
   core-20261202-071225-1ac5d04): median of the card's difference 0.70 and 0.74 of
   the new processor realisation's; largest 2.66e-4 and 6.84e-5 against three times
   2.11e-3 and 1.19e-4; per mode at most 4.6e-9 and 1.1e-9; low shells 5.7e-9 and
   4.1e-9. The clause of the card check that failed as written, and its failure
   under the first rule of decision 0067, stay in the release file. Owed by core, as
   for every release: the byte comparison of the release processor build against
   its published build.
2. The chain script's retention (`KEEP_RST`, `KEEP_RST_LIST`) did not reach a chain
   entered through the queue. `nrpic-run submit --launcher chain` now takes
   `--keep-rst N` and `--keep-rst-list L`, checks them as the chain script does
   before anything is registered, passes them to the chain's start and records them
   in the manifest; absent, nothing changes (the helper compared environment,
   manifest and `chain/config.sh` with the earlier tool; the suite of the harness
   passes, 162 of 162 checks of the run tool, 0 files failing, rerun by the
   orchestrator). The dispatcher is restarted on this commit.
3. Still open, for the owners: a wrapper that continues a cut chain starts the chain
   script again, which rewrites the chain's settings from its environment; the
   wrappers of Tracks C and D do not pass the two variables, so a continued chain
   would keep every file again. Each owner passes them on in its wrapper before it
   continues a chain that was started with retention.
4. An owner merges main before using the options: the queue runs the owner's own
   copy of the run tool.
