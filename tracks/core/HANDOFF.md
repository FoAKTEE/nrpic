# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-02 ~06:47Z, batch 57, session core-lead-57): a round without new AthenaK
source. Release core-v0.11 is on main (tag on 01202bb7). **Candidate core-v0.12 (several
scalar fields, branch `core/multi-field`, head 2bbc068b on origin, source of athenak/ at
1bf92df8) is still HELD FOR RULING**: the deciding test that decision 0067 item 2 fixed gave
outcome (b) as written. `core/multi-field` is NOT merged into `core/nrpic`,
`scratch/core/exe/core_nrpic_v12/` does NOT exist, no changelog section, no interface texts.
By 0067 item 2(b) no card run with several fields is to be used until the orchestrator rules
again. Gate G2 of core is NOT met (`stage/G2/OPEN.md`). Owner: core, branch `core/nrpic`,
worktree `/data/haiyangw/nrpic/wt/core`.

## Done in this session (journal `JOURNAL.md`, entries from 2026-12-02T06:18Z)

1. **Prediction K3R** (06:18Z, committed before the run; my point prediction (a), with the
   weak point named: a per-shell inequality of two random quantities at 204 shells).
2. **K3R** core-20261202-061856-69947f5: K3P2's command (core-20261202-054234-383dbc3) with
   `time/cfl_number=0.25000000000025`, branch processor build, 1 core, 1353 s, exit 0.
3. **Judgement** core-20261202-064220-2d87ae6 (`analysis/b57/k3r_judge.py`, figure
   `fig_k3r.png`): rule [1] fails (27 of 116 Q_1, 16 of 88 Q_2 shells with the processor pair
   below one third of card minus processor; median ratios 0.98 and 1.15); rule [2] holds (D_s at
   most 2.45e-9 and 6.9e-10 against 1e-8). Outcome (b). `RELEASE-v0.12.md`: first line HELD FOR
   RULING with the numbers (earlier first lines kept), new section "The deciding test of
   decision 0067 item 2".
4. **KD** core-20261202-064338-5c239fd (`analysis/b57/k3r_stats.py`, `fig_k3r_stats.png`;
   not part of the rule): the three per-shell differences have one distribution (medians
   1.55e-5, 1.47e-5, 1.61e-5; KS p = 0.46, 0.50).
5. **KEEP_RST** (0067 item 3(a)) in `scripts/submit_chain.sh`, commit 3b8c07ce; test
   `scripts/tests/test_keep_rst.py`; run core-20261202-064455-e9bd4bf: 29/29 and the existing
   `test_submit_chain.py` 70/70. The usage text at the top of the script and `harness/RULES.md`
   were not touched (not core's): both lines proposed to orch.
6. **Posts**: `outbox/20261202T064606Z__to-orch__v012-held-0067b-keep-rst.md` (request: a new
   ruling, with the numbers and two possible rules; KEEP_RST lines) and
   `...__to-E-stoch-inf__v012-still-held-after-0067-test.md`.

## Run next

1. **Read the next ruling** on core-v0.12 (coord/DECISIONS/0068 or later). If it lets the
   release go on: `RELEASE-v0.12.md` section "After the ruling" and "Left for the release
   session" (merge `origin/core/multi-field` 2bbc068b, NOT the local ref core/multi-field;
   `git diff fdbcaf36 HEAD -- athenak/src python problems scripts docs` must equal what core/nrpic
   changed since c5a4b65b, which is now only `scripts/submit_chain.sh` and
   `scripts/tests/test_keep_rst.py` (KEEP_RST, 3b8c07ce): say so in the release file; publish
   `scratch/core/exe/core_nrpic_v12/` from the builds in `scratch/core/tmp/trial_v012/.work/`
   and `scratch/core/exe/core_multi-field/athena_gpu`; changelog from
   `analysis/b55/drafts/changelog_v012.md`; rng.md 6.2 from `drafts/rng.md.v012`;
   multi_field.md with E's sentence (new keys must be in the deck on a fresh start) and
   noise_tensor.md section 5 (the `.tmodes` header's eps2 is -d ln eps1/dN)). If it asks for
   more processor rounding runs: K3R's command with another step factor (e.g.
   `0.25000000000075`), 23 min each on one core, and `k3r_judge.py` extended to several `--rnd`.
2. E's inbox items 52 (two sentences, At_ij time-interpolation question: source read) and 54
   (measured momentum field, U32TO); C's message 55.
3. C2: reproduce h7's 1632 blocks on processors before re-queueing it (`analysis/c2_os/`).

## Files to read first

`STATUS.md`; `RELEASE-v0.12.md` (first line and the section of batch 57); the batch-57 entries
of `JOURNAL.md`; decision 0067; the outbox post of 20261202T064606Z.

## Traps

- **A per-shell rule on two rounding realisations of equal size fails by chance at about a
  fifth of the shells**; ask for distributions or several realisations before writing one.
- **A card run's dump times are not the deck's dump_dt**: the dump falls at the first cycle past
  it; a processor reference must run past that cycle.
- **nrpic-run needs a clean tree** (untracked files count): develop scripts in
  `scratch/core/tmp/` while a run is open, bring them in afterwards.
- **Registrations made by the dispatcher land on the branch the entry was made from.**
- **The clock**: write journal headings from `date -u` at the moment of writing (this session
  corrected four headings written by estimate).
