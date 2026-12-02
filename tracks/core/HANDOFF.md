# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-02 ~06:20Z, batch 55, session core-lead-55): a round without new AthenaK
source. Release core-v0.11 is on main (tag on 01202bb7). **Candidate core-v0.12 (several
scalar fields, branch `core/multi-field`, head 2bbc068b on origin, source of athenak/ at
1bf92df8) is HELD FOR RULING**: its card check q0145 ran and one clause failed as written
(below). By decision 0063 item 2 the session stopped the release: `core/multi-field` is NOT
merged into `core/nrpic`, `scratch/core/exe/core_nrpic_v12/` does NOT exist, no changelog
section, no interface texts for the clerk. Gate G2 of core is NOT met (`stage/G2/OPEN.md`).
Owner: core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`.

## Done in this session (journal `JOURNAL.md`, entries from 2026-12-02T05:37Z)

1. **q0145 closed**: run core-20261202-042915-2bbc068, Slurm job 6045 COMPLETED (exit 0:0,
   1 min 12 s); its registration was only on the local branch ref core/multi-field (f6f5ac11,
   not on origin): brought in with `git checkout f6f5ac11 -- <manifest>`, then `nrpic-run finish`.
2. **Judged** with `analysis/b55/mf_card_judge.py` (runs the branch's `mf_card.py` unchanged,
   then the card-against-processor clauses; rules in prediction KC, 05:37Z). First reading
   core-20261202-053818-e501fe0 compared the card's second k3 dump (t = 1.5217, the first cycle
   past dump_dt = 1.5) with batch 52's K3P at t = 1.5: two times, not judged. New processor
   reference K3P2 (core-20261202-054234-383dbc3, tlim 1.55, dump at t = 1.5217089415825 as the
   card's). Second reading core-20261202-060615-d1f48d2: K1c, K1r, K2, K4c and the fields of K3c
   hold; **the per-shell Q error of K3c fails: 2.66e-4 (Q_1), 6.84e-5 (Q_2) against 1e-6**;
   breakdown KS core-20261202-060947-86b5e38: 116 and 88 of 214 shells over, from |n| = 9.54
   and 10.82, |n| <= 6 agree to 6e-9, up to 0.29 of the processor's own per-shell error.
   `RELEASE-v0.12.md`: first line HELD FOR RULING with the numbers; section "Card check
   (q0145): judged in batch 55" with the clause table.
3. **Release candidate's builds tested anyway (all held)**: B12 (T15/T16 rerun, 88/88 files
   identical; core-20261202-055249-2989dd2), Q12 (restart test ALL OK; -055253-56c8da8), MP12
   (MPI one rank = serial, two ranks = one; -055328-8f4cd8d). Builds in
   `scratch/core/tmp/trial_v012/.work/`: `build_cpu_v12rc` (36c641be), `build_cpu_mpi_v12rc`
   (3b9b6f92), `build_omp_v12rc` (846d1e4b, untested).
4. **Posts**: outbox `20261202T061123Z__to-orch__v012-held-for-ruling.md` (request: ruling,
   with the discriminating run) and `...__to-E-stoch-inf__v012-held-for-ruling.md`.

## Run next

1. **Read the ruling** (coord/DECISIONS/0067 or later). If it asks for the discriminating run:
   K3P2's command (manifest of core-20261202-054234-383dbc3) with the step changed at rounding
   (e.g. `time/cfl_number` changed in the 12th digit; check that the deck's step is set by the
   cfl), about 23 min on one core; then `analysis/b55/k3c_shells.py`-style comparison of the two
   processor runs per shell (needs a small variant taking two case directories). If it lets
   the release go on: `RELEASE-v0.12.md` section "After the ruling" and then "Left for the
   release session": `git merge --no-edit origin/core/multi-field` (2bbc068b; note the local
   ref core/multi-field is at f6f5ac11 with one more manifest commit; merge origin's), check
   that the trees of athenak/src, python, problems, scripts, docs equal those of the trial merge
   fdbcaf36 (it lives only in the clone `scratch/core/tmp/trial_v012`: compare `git rev-parse
   <commit>:<path>` in both), publish `scratch/core/exe/core_nrpic_v12/` (athena_cpu =
   build_cpu_v12rc, athena_cpu_mpi, athena_cpu_omp, athena_gpu = copy of
   `scratch/core/exe/core_multi-field/athena_gpu`, examples from core_multi-field/examples,
   COMMIT, SHA256SUMS, READY from `analysis/b55/drafts/READY_v12`), CHANGELOG section from
   `drafts/changelog_v012.md`, rng.md from `drafts/rng.md.v012`, multi_field.md section 7 card
   paragraph and E's sentence (below), the release file from `drafts/RELEASE-v0.12.draft.md`
   with the ruling cited.
2. E's inbox item 52 (not blocking): add to `noise_tensor.md` section 5 that the `.tmodes`
   header's eps2 is -d ln eps1/dN; to `multi_field.md` section 2 that new keys must be in the
   deck on a fresh start (the command line refuses unknown names); answer whether either path
   applies the At_ij kick with a first-order time interpolation (source read needed).
3. C2: reproduce h7's 1632 blocks on processors before re-queueing it (`analysis/c2_os/`).
4. Track C's item (c) of message 43 (shear flow ending with reason 6 on mesh B at lmax >= 8).

## Files to read first

`STATUS.md`; `RELEASE-v0.12.md` (first line and the two newest sections); the batch-55
entries of `JOURNAL.md`; the two outbox posts of 20261202T061123Z.

## Traps

- **A card run's dump times are not the deck's dump_dt**: the dump falls at the first cycle
  past it; a processor reference must run past that cycle (K3P2), not stop at tlim = dump time.
- **Per-shell relative errors magnify rounding at weak shells**; a clause on them needs a
  processor-against-processor spread first (KP of v0.11, the proposed run here).
- **Registrations made by the dispatcher land on the branch the entry was made from**, in that
  worktree, possibly not pushed: bring them in by commit id.
- **nrpic-run needs a clean tree**; stagger concurrent local runs (each commits at submit and
  at finish).
- **The clock**: write journal headings from `date -u` at the moment of writing.
