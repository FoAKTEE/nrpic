# 0087 Migration to NCSA Delta: what was made ready, the tests of the port, the rules there

Status: ACCEPTED · 2026-12-04 (03:41 PST) · orchestrator (decision 0017)

The user's instruction of 2026-12-04: "we want to do migration and production running for
numerical relativity simulation on delta cluster, you need to git track and push everything
and write a clean handoff file so that I can put it to delta". The allotments stand.

1. Everything is tracked and pushed (verified 03:30 PST: every worktree clean, no commit
   only on this machine, 52 branches and 35 tags on the remote). Two leftovers of sessions
   cut on 2026-11-20 were committed as found (branch `core/oblate`: journal entry 10 and
   six figures; branch `core/mpi`: one run manifest); six branches that were ahead were
   pushed. The orchestrator's records that lived only in `scratch/orch/` and
   `scratch/core/exe/` are now tracked under `tracks/orch/records/` (session reports per
   owner of wave 3, 87 batch results, the READY, COMMIT and SHA256SUMS texts of 45
   published executables, the queue as it stood). Nothing was deleted or moved.

2. The handoff is `HANDOFF-DELTA.md` at the root of the repository, at the tag
   `delta-handoff-20261204`; `CLAUDE.md` points to it. It replaces section 6 of
   `coord/PLAN-cluster-stochastic-inflation.md`. Nothing in it has been run on Delta; every
   statement about Delta is from its public documentation (read 2026-12-04) and labelled.

3. One fact changes the plan: Delta's A100 cards have 40 GB, ours 80 GB. Runs above about
   38 GB on the card (Track B's 256^3 member at eight particles per cell, every 512^3 box,
   Track F's finest pair mesh) do not fit one A100 there: they go to an H200 (141 GB,
   charge factor 3.0), to an A40 (48 GB) where that suffices, or to several cards with MPI.
   The stochastic module on several ranks (branch `core/sf-mpi`, card check q0176 has run)
   therefore becomes the next release, `core-v0.14`, before anything else of core.

4. The tests of the port, D1 to D10 of the handoff's section 6, are fixed now, before any
   run on Delta. No output of this machine is required byte for byte there (another
   compiler, host architecture and MPI); the prediction is on record (text and integer
   outputs equal, floating-point fields at the size of the contraction yardstick).
   Blocking for production of a capability: D1 (builds without a source change), D2 (75 of
   75 items identical between two runs of the same executable), D4 (exact solutions with
   their own criteria), D5 (Python twins), D6(a) (restart exact on a periodic deck), and D8
   (card against processor, judged with both yardsticks made on Delta first: decisions 0083
   item 5 and 0086 item 2) for the card lists that cover it. Several cards: D9, one node
   before more than one. D3 and D6(b) (against this machine's outputs) are recorded, not
   blocking; core prepares the reference set here (one registered run, owed).

5. Rules on Delta (handoff section 4). The user's guardrail of five jobs of the account,
   queued and running together (decision 0033), was set on this machine; it is KEPT on
   Delta until the user names another number there. The pause at 95 per cent of the weekly
   usage, "nothing deleted without the user's word", "nobody outside is contacted" and the
   registration of every run hold unchanged. Processor work heavier than a minute runs in
   a job of the `cpu` partition, never on a login node (16 cores and 37 GB per user
   there). arXiv is fetched from ONE machine only, this one, while the knowledge base stays
   here (the fetch tool's lock is per machine).

6. Harness: the machine file is chosen by the host name; a cluster has many. New:
   `harness/env/machines/ALIASES` (regular expression, machine) read by `host()` of
   `harness/lib/nrpic_harness.py`, and `harness/env/machines/delta.sh` with five
   placeholders to fill on the first day there. Tested here: the alias on ten names; the
   harness tests of the environment and of `nrpic-run` (15 of 15, 162 of 162). Known and
   not done (handoff section 8): account and memory options are not passed uniformly by
   `scripts/gpu_batch.sh` and `scripts/submit_chain.sh` (core, with its fake-Slurm tests);
   the launcher `local` of `nrpic-run` has no form that runs in a `cpu` job; the MPI notes
   use `mpirun`, which Delta does not have.

7. Open for the user (handoff section 9): the allocation's account names and size, a
   larger quota on `/work/hdd`, the job cap there, where the sessions run, which runs to
   continue rather than start again.

8. Order of work here from today: (a) core reads q0176 and releases `core-v0.14` if its
   clauses hold by the standing rules, and makes the run scripts take account and memory
   options uniformly; (b) the leads read the finished entries (F: q0162, q0166; E: q0169,
   q0170; A: q0174; core: q0173); (c) source item S2 (the vacuum slice with the
   constraints) as planned. Pace as in decision 0085.
