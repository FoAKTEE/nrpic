# Harness rules and commands

State on 2026-11-20 (wave 3; decisions 0016 to 0019). The commands live in `harness/bin/` on main and reach every branch with
`nrpic-ctx sync`. Call your own worktree's copy, `harness/bin/<command>`, from your worktree
(the commands act on the worktree you are in; a command started in a data root of the main
checkout such as `scratch/` refuses). Each prints its usage with `--help`. They build their
environment from fixed values and the passwd entry, never from the session's variables, and
run with `python3 -I`. Owners, branches, worktrees: `CLAUDE.md`. Specification: brief 11.3-11.7.

## Every session

```text
always  test -e /data/haiyangw/nrpic/locks/PAUSE   before every step and at least every ten minutes; if it
                                               exists: start nothing, commit, journal where you stopped,
                                               return "paused" (section "Pause flag" below)
start   harness/bin/nrpic-ctx sync            merge main into your branch (refuses uncommitted tracked
                                               changes; on a conflict it aborts and names the files)
        harness/bin/nrpic-ctx brief           who you are, gate, next, inbox, how far main is ahead
        harness/bin/nrpic-ctx inbox --show    messages to you or to all, not yet acknowledged
        harness/bin/nrpic-ctx ack <n|file>... acknowledge what you have read (committed)
work    harness/bin/nrpic-ctx show <ID> [file]   another owner's file at the tip of its branch
        harness/bin/nrpic-ctx post ...           a message or proposal to another owner (committed)
        harness/bin/nrpic-run submit ...         every processor run (registered)
        harness/bin/nrpic-queue add ...          every card run: the shared queue submits it (below)
end     rewrite tracks/<ID>/STATUS.md (keys below, at most 60 lines) and tracks/<ID>/HANDOFF.md
        (keep a line `Run next: <exact command>`); append to JOURNAL.md
        (`nrpic-ctx template JOURNAL-entry` prints an entry); commit; git push -u origin <branch>
```

## nrpic-ctx: context sharing (brief 11.3)

| Command | What it does | Writes |
|---|---|---|
| `sync` | `git merge --no-edit main` into the own branch; lists new decisions and changed areas | own branch (merge) |
| `brief [--hook]` | at most 40 lines: owner, gate, headline, next, blockers, inbox, main ahead, remote, tree, HANDOFF's `Run next:`; `--hook` takes the cwd from the JSON of a SessionStart hook on stdin and never fails | nothing |
| `inbox [--all] [--show] [--count]` | messages addressed to me or to `all`, not acknowledged; numbered | nothing |
| `ack <n\|file\|path>... \| --all [--note T]` | appends `<path> TAB <UTC> TAB <note>` to `tracks/<me>/inbox_acks.txt` and commits it; a line written by hand that names the message without the leading `tracks/` (`<ID>/outbox/<file>`), as `<branch>:<path>` or by its file name counts as the same message for `inbox`, `board` and `digest` | own branch |
| `post --to <ID\|all> --type T --slug S --body ...` | writes `tracks/<me>/outbox/<UTC>__to-<ID>__<slug>.md` from `harness/templates/outbox_message.md` and commits it; `--reply-by YYYY-MM-DD`, `--refs a,b`, `--body-file F\|-` | own branch |
| `show <ID> [file] [--branch B] [--log N]` | a file of `tracks/<ID>/` at the tip of ID's branch (default `STATUS.md`; a leading `/` means a path from the repository root) | nothing |
| `board [--write]` | every owner: branch tip, behind/ahead of main, gate, headline, next, blockers, inbox, budget; other branches; every message with who acknowledged it; `--write` puts it into `coord/BOARD.md` (orchestrator) | nothing, or `coord/BOARD.md` |
| `digest [--week YYYY-Www] [--write]` | gates, results, blockers, commits of the week, cross-owner requests picked up or not, the audit; `--write` puts it into `coord/digests/<week>.md` (orchestrator) | nothing, or the digest |
| `audit [--since REV] [--branch B]` | read-only: (1) commits on a branch (range `main..<branch>`) touching paths outside `tracks/<ID>/` and main's `tracks/<ID>/OWNERSHIP`, conflict resolutions in merges, merges of another owner's branch; (2) files above 1 MB added on a branch, and the known ones on main; (3) tracked files under an ignored root; (4) run manifests whose status is not a standard word (completed, failed, stopped, superseded, registered, running, submitted): those of waves 1 and 2 summed per owner and not counted (decision 0016), each later one a finding; notes: ignore rules that hide owners' files, run directories without a manifest, figures without a script, uncommitted worktrees, malformed messages, acknowledgement lines not written as `tracks/<ID>/outbox/<file>`. Exit 1 on findings | nothing |
| `owners`, `template NAME [--id ID]` | the owner table; a template of `harness/templates/` with the placeholders filled | nothing |

Rules the command enforces or relies on:

- Write commands (`sync`, `post`, `ack`, `board --write`, `digest --write`) act only on the
  worktree you are in and only on an owner's branch; `-C` is refused for them. The
  orchestrator posts from the main checkout into `tracks/orch/outbox/` on main.
- `post` and `ack` commit path-limited (`git commit -- <file>`), retrying while
  `index.lock` exists. One writer of the index per worktree: a helper passes `--no-commit`
  and hands the file to the lead.
- Reading: a message is read from the sender's own directory `tracks/<sender>/outbox/` on
  the sender's own branches only (canonical branch first, then its temporary branches; the
  first copy wins), never from copies that reached other branches through main. Every
  message therefore appears exactly once, before and after merges.
- A message is never edited after it is posted; a correction is a new message. The file
  name routes it (`__to-<ID>__`); the front matter must agree (audit notes disagreements).
  Types: `info`, `request`, `proposal`, `interface-change`, `blocker`, `kb-request`.
- A proposal that changes shared content or core is a message of type `proposal` or
  `interface-change` to `orch` (or `core`), with code on a branch `proposal/<ID>/<slug>`.
  Once accepted it becomes `coord/DECISIONS/NNNN-*.md` (template `harness/templates/ADR.md`)
  and reaches everyone with the next `sync`.
- STATUS.md keys read by `board` and `brief`: `gate`, `headline`, `last-result`, `next`
  (`1. ... 2. ... 3. ...`), `blockers`, `needs`, `offers`, `budget`, one per line as
  `key: value`, continuation lines indented (template `harness/templates/STATUS.md`).

## nrpic-wt: worktrees (brief 11.2)

| Command | What it does |
|---|---|
| `list` | every worktree: branch, owner, head, clean or dirty, behind/ahead of main, pushed or not |
| `check [ID\|name\|path]` | rows `[wt]` (path `wt/<ID>`, branch of the owner), `[build]` (no symbolic link into another worktree or the main checkout), `[copy]`, `[kokkos]` |
| `new ID [--name N] [--branch B] [--base REF] [--kokkos]` | orchestrator, main checkout only: `git worktree add` on the owner's branch (existing, or new from main); temporary worktrees are `wt/<ID>-<x>` on `core/<x>`, `kb/<x>` or `track/<ID>--<x>`; copies the files of `harness/wt_copy.list`; `--kokkos` initialises the submodule by reference; then `check` |
| `retire ID` | checks that the tree is clean and the tip is pushed, tagged or on main, and prints `git worktree remove ...` for a person; it removes nothing (brief 11.2: after asking the user) |

## nrpic-doctor: isolation self-test (brief 11.4)

`harness/bin/nrpic-doctor` in your worktree prints one line per row: `wt build venv env
scratch guard main kb gpu ctx git stop`, each PASS, FAIL, MISSING (the component is not built,
installed or synced yet) or SKIP (does not apply to this owner); exit 0 only if all pass or
skip. `--rows a,b` selects rows, `--all` checks every owner's worktree read-only (from the main
checkout). It writes no worktree: a probe file in `scratch/<ID>/tmp/` and throwaway
repositories in `scratch/<caller>/tmp/nrpic-doctor-*` that it removes. The guard, main, scratch
and stop rows feed the JSON of a Claude Code hook to `harness/hooks/pre_tool_guard.py` and
`stop_gate.sh`. State of `--all` on 2026-11-20 (wave 3, hook installed): every row PASS in all nine worktrees
(`git`: tree clean, hook installed, a 6 MB file and a fake secret rejected) except `kb`, where `kb
status` did not finish within 60 s in any worktree: it counts the rows of the kb writer's working
database while kb ingests (more than 400 s at that time). With `--all` it now runs once per distinct
`kb/` tree, with 180 s.

## nrpic-run: runs (brief 11.6, 13.1; decisions 0006, 0012, 0014, 0019)

`harness/bin/nrpic-run --help` has the whole usage. What every owner needs:

```text
submit --kind scouting|production --gate G<k> --purpose TEXT [--launcher local|batch|chain]
       [--package DIR]... [--input PATH]... [--cores N] [--wait S] [--list FILE] [--gpu-hours H] [-- <cmd>]
status [<run_id>] · finish <run_id> · verify <run_id> · budget · stop <run_id> · lint [--all]
```

- Run id (decision 0016 item 2, amending 0012): the form `nrpic-run` writes is the rule,
  `<short owner>-<YYYYMMDD-HHMMSS UTC>-<commit7>` with short owner A..F, `core`, `kb`, `orch`
  (`A-20261119-093015-3f9c2ab`). The long form of waves 1 and 2 (`A-emd-pbh-20261115-...`) stays
  valid for the runs that carry it; every command reads both. Do not invent a run id by hand.
- `$NRPIC_RUN_DIR` (the output directory `scratch/<ID>/<run_id>/`) and `$NRPIC_RUN_ID` exist only
  inside the run: in its environment, and as text that nrpic-run itself replaces in the command's
  arguments. The local launcher starts the command WITHOUT a shell. So write them in single
  quotes, `-- python3 x.py --out '$NRPIC_RUN_DIR'` (nrpic-run substitutes it, from wave 2b on), or
  let the script read `os.environ["NRPIC_RUN_DIR"]`, or `-- bash -c 'python3 x.py --out
  "$NRPIC_RUN_DIR"'`. Unquoted or in double quotes your own shell expands it first, to nothing
  (the variable is not set in your session). Before wave 2b a single-quoted `'$NRPIC_RUN_DIR'`
  reached the program literally and made a directory of that name in the worktree root (core,
  A, B, D, E, F and kb in wave 2): delete such a directory by its literal path, never commit it.
- Which Python: under `nrpic-run` (and `nrpic-env exec`) PATH is built from the machine file, with
  `<worktree>/.venv/bin` first when the venv exists. `python` and `python3` in a command are then
  the worktree's venv (packages of `harness/env/uv.lock` plus `tracks/<ID>/env/requirements.txt`),
  not your session's interpreter and not another venv: a tool with its own environment (kb's
  `kb/.venv`) is called by its full path or adds what it needs to the track's requirements.
  Without a venv `python3` is `/usr/bin/python3` (no numpy) and `python` does not exist.
- Where a run's records are written: the manifest `tracks/<ID>/runs/<run_id>/manifest.json`
  (committed on the own branch at submit and again at finish); in `scratch/<ID>/<run_id>/` the
  outputs, `run.log` (local runs), `sha256sums.txt` (at finish) and `.nrpic/launch.json`,
  `.nrpic/result.json` (how the run was started and ended), `.nrpic/sha256cache.json` (the checksum
  cache, below); `.nrpic/` is not checksummed. Nothing else is written into the worktree.
- Checksums of outputs (decision 0039 item 5): `finish`, `verify` and `nrpic-stage verify` hash through
  the run directory's cache `.nrpic/sha256cache.json`, one entry per relative path with the file's size and
  modification time in nanoseconds when it was hashed. A file is read again only when it is new, when its
  size or modification time differs from its entry, or when it had been modified less than 2 s before it was
  hashed (a later write in the same clock tick could keep the time). A checksum taken from the cache proves
  unchanged size and modification time since it was hashed, not bytes read again: a change that keeps both
  (a byte rewritten and the time restored with `touch -d` or `cp -p`) is not seen by a cached pass. `--full`
  (`finish <run_id> --full`, `verify <run_id> --full`, `nrpic-stage verify ... --full`) reads every byte and
  rewrites the cache. Up to four files are hashed at once, never more. Both commands print how many files were
  hashed again and how many were taken from the cache. A checksum that differs from `sha256sums.txt` fails as
  before, from the cache or not. An unreadable cache is ignored (every file hashed); the cache is an untracked
  file in the run directory, so a gate that must rest on bytes read is verified with `--full`.
- Runs continued in place (decision 0039 item 5). A chain cut by preemption, by the queue cap or by its
  segment cap is continued from its own restart file by a `--cmd` wrapper of the shared queue (next section),
  which appends one record to the manifest's optional top-level list `continuations` and commits the manifest
  path-limited. A record is an object with `at` (when: ISO 8601 to the second with a zone, `Z`, `+HH:MM` or
  `+HHMM`), `from_restart` (the restart file it resumes from, or `null` when the chain had none yet), `by` or
  `via` (who: the wrapper and its queue entry), and at least one of `job_id` (the Slurm job it submitted,
  digits), `segments_used_before` (integer >= 0) and `max_segments` (the cap after it, integer >= 1); further
  keys (`reason`, `kind`, `status_before`, `extra_athena_args`, `predictions`) are free. Records are appended
  in order of `at`. Example: `{"at": "2026-11-24T13:07:12-0800", "job_id": "5210", "from_restart":
  ".../rst/esflk.00005.rst", "segments_used_before": 5, "max_segments": 12, "via": "harness/bin/nrpic-queue
  --cmd tracks/D-bh-dress/g2long/tools/continue_chain.sh"}`. `finish` accepts such a manifest; a malformed list
  is refused (by finish, `verify`, `nrpic-stage verify` and the pre-commit hook) with what is wrong. A run
  closed before its last record (its `finished` earlier than the record's `at`) is open again: `nrpic-run
  finish <run_id>` closes it again without `--status`, from the chain's STATUS, once no job of it is in
  squeue; until then `verify`, `lint` and the stage check name it. Card-hours of a chain are the sum over every
  job it ever had (launch, `chain/events.log`, the records' `job_id`): sacct's ElapsedRaw per job, else the
  job's own segment logs `chain/seg<NNN>.job<ID>.*.log`, else 0 and named; the manifest records the sum in
  `resources.gpu_hours`, the parts in `resources.gpu_seconds_by_job` and how in `resources.gpu_hours_basis`.
  The second close takes the unchanged outputs' checksums from the cache and hashes the new ones.
- Clean tree: the code of the run must be the commit. Helpers sharing one worktree pass
  `--package <their directory>`: then the package, the inputs and the shared code (athenak/,
  python/, scripts/, harness/, problems/, ...) must be clean; other helpers' work elsewhere in
  `tracks/<ID>/`, and from wave 2b an untracked file outside `tracks/` and the shared code (a
  finder's summary written into the worktree root, D in wave 2), is recorded in
  `manifest.git.outside_package`, not refused. A tracked file changed outside `tracks/` is refused.
- A local `python ...` command needs the worktree's `.venv` (`nrpic-env create --no-kokkos`;
  `.venv/` is ignored, the tree stays clean); `--allow-no-venv` for a standard-library script.
- Batch lists: every deck and restart file of the list is checksummed at submission, so a restart
  file that an earlier line of the same batch writes cannot be listed: a restart needs a job of its
  own (E-stoch-inf, wave 2: U4 after U2). Large dumps: read them sequentially or right after the card
  job (numpy's memory map read cold 128^3-256^3 dumps at 3.6 MB/s where `dd` gave 124 MB/s; E, wave 2b).
- Cores: a local run asks `--cores N` of the owner's allotment (decision 0006; 0019 item 7: at most
  six per session). When the owner's live local runs leave fewer free (another helper's long runs),
  `--wait SECONDS` waits for them instead of refusing (looks every 30 s, a line every 5 min, at most
  SECONDS; then the usual refusal), e.g. a lead's check behind a helper's production-like runs.
- One route and the queue cap (decision 0033, set by the user). Card runs are submitted only by
  `nrpic-queue add` (next section); `nrpic-run submit` with launcher batch or chain is for the queue's
  dispatcher. Called directly it refuses, registers nothing and prints the line to use instead,
  `harness/bin/nrpic-queue add --label <label> -- <the same submit arguments>`; `--dry-run` stays open to
  everyone. Outside a dispatch, a local run (`nrpic-run submit` without a card launcher) and `nrpic-env exec`
  put `harness/shims/slurm` first on the command's PATH: there `sbatch`, `srun` and `salloc` are stubs that
  print the rule and exit 2, so whatever the command calls (`scripts/gpu_batch.sh`, `submit_chain.sh`, a
  prefix such as `timeout` or `env`, a script that calls another, Python) submits nothing, and commands that
  only mention Slurm (`grep -c sbatch`, `submit_chain.sh --status` and `--stop`, which use squeue and scancel)
  run as before. A command whose first word is sbatch, srun or salloc is refused before it is registered. A
  `--background` local run always gets the stubs. Known and open: a call by absolute path (`/usr/bin/sbatch`)
  or with a PATH of its own passes; only a limit on the Slurm side or the tool-guard hook closes that. The
  dispatcher marks the commands it runs (`NRPIC_QUEUE_DISPATCH=<entry id>:<token>`), valid while that entry is
  being dispatched with that token, in its owner's worktree, and the dispatcher holds `locks/queue/submit.lock`;
  it is the one variable of the caller nrpic-run and nrpic-env read. Inside a valid dispatch the PATH is left
  as it is, so nothing of the stubs reaches a job (a chain's job resubmits its next segment with the real
  sbatch). nrpic-run builds a job's environment from files, so the marker does not reach the jobs nrpic-run
  submits; it does reach a job that a `--cmd` wrapper submits itself (sbatch or the scripts), where it is no
  longer valid once the dispatch has ended: a wrapper tests its dispatch with `harness/bin/nrpic-queue
  check-dispatch` (exit 0 only while valid), never with `[ -n "$NRPIC_QUEUE_DISPATCH" ]`. The marker gates the
  route only: with it, `submit` still refuses a card run when five jobs of the account are in the Slurm queue
  (pending, held and running, all owners together; `squeue -r`, every task of a job array one each) or when
  `squeue` does not answer. Nothing lifts the cap. Never submit by sbatch or the scripts directly; start no
  sequencers. The cap, the count and the checks live in `harness/lib/nrpic_harness.py` (`QUEUE_CAP`,
  `queue_count`, `queue_dispatch_problem`, `with_slurm_shims`), one definition for the tools.
- Budget: the GPU-hour allotment of decision 0006 as amended by 0014 on main, per gate, summed
  over all branches of the owner; card-hours of hand-written manifests (`card_hours`) count
  toward their gate. A request above eight card-hours is noted (0014: announce it in STATUS.md).
  One lock per owner (`locks/nrpic-run.<ID>.lock`) covers the budget check and the run id.
- Hand-written manifests of waves 1 and 2 count as registered (decision 0016 item 3). They are
  read with defaults and never fatal: status words done/finished/ok -> completed, "failed (exit
  1)" -> failed, cancelled -> stopped, superseded kept, none -> unknown; output directory from
  `outputs.dir`, `output_dir` or `output_directory`. `lint` lists what was read with defaults
  (`--all`: every owner); `finish` and `stop` refuse runs nrpic-run did not register; `verify`
  checks what they record. A stage package lists them in EVIDENCE.md and `nrpic-stage verify`
  then waives their failures of the manifest check.
- From wave 2b (2026-11-19) on every run goes through `nrpic-run submit` (helpers sharing a
  worktree: `--package DIR`) and is closed with `finish`. `nrpic-ctx audit` counts a later
  manifest with a non-standard status word as a finding; its failures are not waived (only a
  line of `coord/WAIVERS.md` waives them, below).
- The orchestrator's own runs (owner `orch`, from wave 3): `harness/bin/nrpic-run submit ...` in the
  main checkout. Manifest `tracks/orch/runs/<run_id>/manifest.json` on main, output
  `scratch/orch/<run_id>/`, run id `orch-<YYYYMMDD-HHMMSS>-<commit7>`. Other agents write and commit on
  main at the same time, so the check is always that of `--package`: the code roots (athenak/,
  python/, scripts/, harness/, problems/, cosmo/, kb/), the packages (under `tracks/orch/`) and the
  inputs must be clean; changes elsewhere (coord/, CLAUDE.md, another agent's files, staged or not)
  are recorded in `manifest.git.outside_package`. The manifest is committed path-limited (`git commit
  -- <manifest>`, waiting while `index.lock` exists), so nothing another agent staged goes with it;
  push main afterwards (`git push`; `git pull --no-rebase --no-edit` first if it moved). Allotment:
  decision 0006 has no row for orch, so no card-hours and six cores at a time (decision 0019 item 7)
  until a decision gives it one. `lint --all` lists orch's runs.

## Shared card queue: nrpic-queue (decision 0033)

At most five jobs of the account are in the Slurm queue at once (pending, held and running, all owners
together). One route: card runs are submitted only by `nrpic-queue add`; `nrpic-run submit` with a card
launcher is for the dispatcher. Every card run goes into one machine-wide queue; one dispatcher, started by
the orchestrator, submits the next entry whenever fewer than five jobs are queued, so the two cards are used
in turn; its cap keeper reports an excess that came in by any other way (it cancels nothing). Owners start no
sequencers of their own. `harness/bin/nrpic-queue --help` has the whole usage.

```text
add --label L [--after LABEL] [--priority N] [--note T] [--no-check] -- <arguments of nrpic-run submit>
add --label L [--after LABEL] [--priority N] [--note T] --cmd 'LINE'    (a line that submits at most one job)
list [--all] [--owner ID] · show ID · status · audit [--all] [--owner ID] · check-dispatch
remove ID · retry ID [--from-zero] · mark-done ID
run [--poll S] [--cmd-timeout S] [--keeper S] [--keeper-confirm S] · stop [--wait S] · clear-alert   (orch)
```

- Who (identity from the path): a command that changes the queue (add, remove, retry, mark-done, run, stop,
  clear-alert) acts on the worktree you stand in. `-C` must name that same worktree; only the orchestrator,
  standing in the main checkout, names another one (`-C wt/<ID> add ...` queues a run for that owner, recorded
  as added by orch; the entry is the owner's and runs in the owner's worktree). From a data root (`scratch/`,
  ...) or outside a worktree these commands refuse; run, stop and clear-alert need the caller in the main
  checkout. list, show, status and audit read from anywhere. remove, retry, mark-done: an owner its own
  entries, orch any. Any copy of the command works; the state belongs to the machine.
- Submitting a card run: commit first, then from your worktree, with the arguments you would have given
  `nrpic-run submit` (launcher batch or chain; `nrpic-run submit --dry-run` checks them at once):
  `harness/bin/nrpic-queue add --label ball-m2 -- --kind scouting --gate G2 --purpose "..." --launcher chain
  --gpu-hours 4 --package tracks/A-emd-pbh/ball -- tracks/A-emd-pbh/ball/m2.athinput`. (A direct
  `nrpic-run submit` of a card run prints this line for you, with `--label <label>` to fill in.) It prints the
  entry id (`q0012 added: ...`); write id and label into HANDOFF.md. At dispatch the queue runs your worktree's
  `harness/bin/nrpic-run submit <arguments>` in your worktree root with the harness's clean environment and
  its marker: the run is registered from the commit your worktree has then, and the manifest is committed on
  your branch (push it at your next session end). Keep the queued run's code committed, or put
  `--package DIR` into the arguments: while nrpic-run finds the worktree not clean, the entry waits ("waits:
  worktree not clean since <time>" in `list`; tried again every fifth look), and while a merge, rebase,
  cherry-pick or revert is in progress there it waits too ("waits: worktree in the middle of a merge"). The
  queue never finishes runs: close them with `nrpic-run finish <run_id>` as before (`show ID` names the run).
- One after another: `--after LABEL` waits until that entry of yours is done: none of its jobs in squeue and
  its outcome read as completed (States below). A job is an entry's by its job id (printed by the entry's
  command and new at that dispatch, array tasks included), or by name only when the name is the entry's own
  run id: nrpic-run names a job after its run id and a chain resubmits itself under that name, so a chain
  ends only after its last segment. A generic name (`batch`, `athena`, `chain-<dir>`) is never used: another
  job, the user's own too, may carry it, and two entries never claim one job. An entry after one that failed,
  ended without completing (`incomplete`), ended with its outcome unknown (`unknown`) or was removed stays
  blocked (`status` says so) until that one is retried or marked done, or this one removed.
- Continuing a cut chain from its restart file: `--cmd` with your wrapper (the line runs with bash in your
  worktree root, inherits the marker, so it may call `nrpic-run submit` inside, and must submit at most one
  job), once the entry of the chain has ended without completing (`incomplete`: its chain/STATUS is not
  DONE; a chain that reached its end is `done` and needs no continuation). Not with `--after` that entry: an
  entry after one that ended without completing is blocked. Queue the wrapper, then mark the chain's entry
  done (the continuation's entry carries the run on):
  `harness/bin/nrpic-queue add --label m2-cont --cmd 'tracks/<ID>/.../continue_chain.sh <run_id> 4'`, then
  `harness/bin/nrpic-queue mark-done <id of ball-m2>`. The queue never continues or restarts a chain by
  itself (`retry` of such an entry is refused without `--from-zero`: it would start the run again from
  zero). The wrapper first runs `harness/bin/nrpic-queue check-dispatch || exit 1` (valid only inside
  the dispatch; the variable alone proves nothing, see the nrpic-run section), then resumes
  `scripts/submit_chain.sh <run dir> <deck>` in place with `JOB_NAME=<run_id>` (so the queue recognises its
  jobs), `MAX_SEGMENTS` set (the script's default is 100), the same executable and process name, and records
  the continuation in the run's manifest (one record of `continuations`, nrpic-run section; close the run
  afterwards with `nrpic-run finish <run_id>`); the queue records the job it printed (and knows the chain's
  later segments by the run-id name, which is why `JOB_NAME=<run_id>` matters). It must not leave anything
  running: what is left of its process group when it ends is ended. A wrapper that submits two jobs trips the
  ALERT below.
- Restart files of chains (decision 0067 item 3, accepted as built by 0068 item 4; `scripts/submit_chain.sh`
  of release `core-v0.12` on): a chain longer than four card-hours is started with `KEEP_RST=3` (or more) in
  the environment of `scripts/submit_chain.sh`, unless its plan needs intermediate restart files, which it
  then names in `KEEP_RST_LIST` (names `<base>.NNNNN.rst` or file numbers, spaces or commas). After each
  segment that ended normally the newest n and the named ones are kept and the older ones of that run's
  `rst/` are removed with their companions (`.prt`, `.prt.nwt`, `.sf`, `.amr`); absent, every file is kept.
  The chain records both values in `chain/config.sh` at its start and its jobs read them only from there, so a
  chain running now keeps every file. Files that exist from before are removed only on the user's word
  (decision 0048 item 8). Through the queue (the route of every chain) they are options of `nrpic-run
  submit`: `harness/bin/nrpic-queue add --label <label> -- --kind ... --launcher chain --gpu-hours H
  --keep-rst 3 [--keep-rst-list '<names or numbers>'] -- <deck> [athena args]`. nrpic-run checks them as
  the chain script does (n a whole number of at least 2; a list only with `--keep-rst`, its entries file
  numbers or names `<name>.rst` without a directory or wildcard) and refuses before anything is registered
  (so `nrpic-queue add` refuses at once), passes them to the chain's start as `KEEP_RST` and
  `KEEP_RST_LIST`, and records them in the manifest (`resources.keep_rst`, `resources.keep_rst_list`);
  `--dry-run` prints the two variables. A wrapper that continues a cut chain starts `scripts/submit_chain.sh`
  again, which writes `chain/config.sh` anew from its own environment: it passes `KEEP_RST` and
  `KEEP_RST_LIST` again (from the chain's `chain/config.sh` or the manifest), or the continued chain keeps
  every file from then on.
- Order: the lowest effective priority first. `--priority` 0 and 1 are given only by the orchestrator (0 for
  runs a user request waits for); owners give 2 and more (default 5; the orchestrator uses 2 for runs a gate
  package waits for: decision 0033 item 6). A waiting entry improves by one class for every 8 hours it has
  waited, never past 1, so nothing starves; `list` shows the effective priority (the given one in brackets
  when they differ). Within a priority the owner served longest ago goes first (round robin); within an owner
  the order of adding. `status` lists the next entries in that order.
- States: waiting, submitting (its command runs), submitted (it exited 0; run id, job ids and job name kept),
  failed (non-zero exit for another reason than the waits above or the cap, a timeout, or the dispatcher
  ended during its command; `list` shows the first line of its stderr, `show ID` and
  `locks/queue/out/<id>.<n>.log` all of it, e.g. "refused: beyond the allotment ..." of a budget that queued
  entries used up; fix, commit, `retry ID`), removed. What a command submitted is recorded on every outcome:
  `retry` and `mark-done` refuse while such a job is still queued. An entry that nrpic-run refuses with
  "queue cap" (a job came in between the two counts, such as a chain's next segment) goes back to waiting.
- How a submitted entry ends (decision 0048 item 6; before it, an entry was marked done whatever had
  happened to its jobs, and preempted gate runs dropped out silently). When none of its jobs has been in
  squeue at two looks in a row, the dispatcher reads the outcome: for a chain from the chain's own
  `chain/STATUS` (scripts/submit_chain.sh), for every other entry from the accounting record (`sacct -n -P
  -X -j <ids> -o JobID,State,ExitCode,Elapsed`); job states, reason and chain status are recorded in the
  entry (`acct`, `end_reason`, `chain_status`).
  - `done`: every job COMPLETED; a chain: `chain/STATUS` DONE (it reached its end; a segment preempted on
    the way was continued by the chain itself). For a batch, done says the Slurm job completed; whether each
    member succeeded is in its `batch.list.status` and in `nrpic-run finish`.
  - `incomplete`, "ended without completing": a job PREEMPTED, CANCELLED, FAILED, TIMEOUT, NODE_FAIL or
    OUT_OF_MEMORY (also BOOT_FAIL, DEADLINE, REVOKED), or a chain whose `chain/STATUS` is not DONE (FAILED,
    STOPPED, or QUEUED/RUNNING with no job queued: left between segments, e.g. when Slurm refused its own
    resubmission). `list`, `show` and `status` show it (`ended without completing: <id> <owner>/<label>:
    <reason with the job ids>`); the log says it loudly.
  - Automatic retry: a batch entry (launcher batch, one job, no chain) whose job was PREEMPTED goes back to
    waiting by itself and is dispatched again, at most twice per entry (`auto_retries`; the earlier attempts
    in `earlier_runs`, with their run ids; a retry by hand does not renew the count); the third preemption
    leaves it `incomplete`. A preempted batch starts again from its beginning without harm; each attempt is a
    new run, and the run of a preempted attempt stays registered (it reserves its requested card-hours until
    you close it: `show ID` names it). A chain, and a `--cmd` entry, is never retried by itself.
  - `unknown`, "left the queue, outcome unknown": sacct did not answer, did not know a job, or still listed
    it as running at each of five looks after the jobs left squeue (sacct can lag by a look or two: the entry
    stays submitted meanwhile, "waits for the accounting record"), or no job of the entry was ever
    identified. Logged loudly.
- What you do with an entry that is not done (`status` lists every one; `show ID` says what to do): a batch
  that ended without completing: look at its outputs (`nrpic-run status <run_id>`), close its run (`nrpic-run
  finish <run_id>`, also those of the earlier attempts), then `retry ID` (the submission runs again from its
  start: a new run) or `mark-done ID` (accept it as it is). A chain that did not reach its end: continue it
  with your wrapper (above) and `mark-done ID`. An unknown one: read `sacct -j <ids>` and the outputs, then
  `mark-done ID` or `retry ID`. Entries after it (`--after`) wait until you do. Entries marked done by the old
  rule: `audit` (read-only) lists, for every done entry with recorded jobs, the accounting state of its jobs
  and a chain's `chain/STATUS` ("NOT COMPLETED" for a preempted, cancelled, failed or timed-out job or a chain
  that did not reach its end; `--all` also the other ended entries, `--owner ID` yours); such a run is not
  in the record as finished: queue it again (or continue its chain). audit changes nothing.
- The dispatcher (orchestrator, standing in the main checkout). Start it once:
  `cd /data/haiyangw/nrpic && mkdir -p locks/queue && setsid nohup /usr/bin/python3 -I
  /data/haiyangw/nrpic/harness/bin/nrpic-queue run >> /data/haiyangw/nrpic/locks/queue/nohup.out 2>&1
  < /dev/null &`. Stop it: `cd /data/haiyangw/nrpic && harness/bin/nrpic-queue stop` (writes
  `locks/queue/STOP`; it ends within a second unless an entry's command runs, and removes the file; queued
  jobs are left alone). `status` shows whether it runs, its pid (`locks/queue/dispatcher.pid`) and the age of
  its heartbeat (HUNG when older than three looks); the log is `locks/queue/queue.log`. Every 120 s
  (`--poll`) it reads the outcome of entries whose jobs have left squeue (above), then submits while fewer
  than five jobs are queued. It holds
  `locks/queue/submit.lock` from the count immediately before a submission, through the entry's command, to
  the count after it (nrpic-run accepts the marker only while it is held). The command's output goes to files
  (`out/<id>.<n>.stdout`, `.stderr`, then `.log`), never to pipes, so that nothing it leaves behind can hold
  the dispatcher; it is ended after `--cmd-timeout` (900 s). Its process group is recorded in the entry: a
  restart after the dispatcher was killed ends that group, and waits until it is gone, before its first look,
  and marks the entry failed with what its output shows it submitted. The pause flag does not stop it
  (decision 0026 item 2: a card run uses none of the account's usage). It runs the main checkout's copy of
  the command and of `harness/lib/nrpic_harness.py`: stop and start it again after either changes on main.
- The cap keeper reports, it never cancels (decisions on the second review: an automatic cancel could hit a job
  that is not the program's, or cost the program its own runs, such as a chain waiting between two segments).
  Every 30 s (`--keeper`), also between looks but not while an entry's command runs, the dispatcher counts
  the account's jobs; the user's own count too (the account is also the user's login). An excess above five
  that lasts 20 s (`--keeper-confirm`; a chain's hand-over lasts seconds) gives one ALERT record per distinct
  set of job ids: the count, the entries' jobs, ours without an entry (a run-id name of nrpic-run,
  `<owner>-YYYYMMDD-HHMMSS-<commit7>`, or an absolute working directory, `squeue %Z`, under
  `/data/haiyangw/nrpic`: a route past the queue), the user's own, and what to do. That record does not halt
  dispatching: the dispatcher is the only submitter and submits nothing while the count is at or above five,
  so an excess decays by itself, and nothing stays stopped after it has gone. When the count is back at or
  below five the keeper logs it; the next excess is a new record. `status` shows a standing excess (`EXCESS:
  ...`) and the user's own jobs on a line of their own (`not ours: ...`). Removing an excess is the
  orchestrator's: look, `scancel` by hand what should not be there, then `clear-alert`.
- ALERT: with one route every card job goes through the dispatcher, so when the account's jobs rose by more
  than one around one dispatch (every job new at that dispatch counts, a job the user submits by hand in those
  seconds too; a job the command printed always counts; one unprinted job per name of a running job is taken
  for a chain's next segment) that is a violation: the dispatcher stops submitting, logs ALERT and writes
  `locks/queue/ALERT` (the new jobs, and whether the command printed them); it stays halted until
  `clear-alert`. The orchestrator looks (`status`), cancels what should not run, finds where each job came
  from, fixes or removes the entry and runs `cd /data/haiyangw/nrpic && harness/bin/nrpic-queue clear-alert`.
- State, untracked, one flock for every change: `locks/queue/entries/<id>.json`, `out/`, `queue.log`,
  `submit.lock`, `dispatcher.{lock,pid,json}`, `STOP`, `ALERT`, `nohup.out`. Change it only through the command.

## nrpic-stage: stage check (brief 13.3; decision 0012)

`collect <ID> G<k>` (kb: `KB-G<k>`, brief 12.10; `--stdout` prints instead of writing),
`verify <ID> G<k>`, `report <ID> G<k> [--decision TEXT]`. A package `tracks/<ID>/stage/G<k>/`
is STAGE_REPORT.md (from `report`), EVIDENCE.md, OPEN.md, CHECKLIST.md (from `collect`),
VERIFIER.md (the verifier's report, decision 0016 item 1; VERIFIER_REPORT.md is accepted too),
REVIEW.md where the lead rechecked helpers, and the scoping text (SCOPE.md or SCOPING.md beside
them, or the track's scope directory, named in the report). No REPORT.md. `report` run again
keeps the "Decision requested" text and every section it does not generate; write your own
analysis in sections of your own. `collect` adds the orchestrator's rulings on the criteria
(decisions 0013, 0016) and keeps the status and evidence of unchanged items; for kb's KB-G2 it
adds the thresholds of the charter's section "Gates of the knowledge base" (0016 item 6).

`verify` and the hand-written manifests of waves 1 and 2 (decision 0016 item 3). Hand-written
means not written by nrpic-run: no `schema`, or a hand registration that copied it (a
`registered_by` field, a launcher such as "local (hand registration)", top-level fields
nrpic-run never writes such as `card_hours` or `output_dir`); such a manifest is checked for
what it records, not against the template. One dated before 2026-11-19 whose run an EVIDENCE.md
of the track names (this gate's or an earlier gate's; the full run id, or its
`-HHMMSS-<commit7>` suffix as in "analyses -174912-b122e01") counts as registered: its failures
of the manifest check are listed under `runs-waived` (WARN) and do not fail the package. A range
"X ... Y" is not expanded; name each run. An unlisted one still fails `runs`, and the message
says how many to list.

The run check and the output checksums (decision 0039 item 5): a manifest with a well-formed
`continuations` is checked as nrpic-run's; a malformed list, or a run continued after it was closed and
not closed again, fails `runs` with what is wrong. Output checksums go through each run directory's cache
(nrpic-run section): row `checksums` of VERIFY_RESULTS.md gives how many output files were hashed again
(bytes read) and how many were taken from the cache, and states that a cached entry proves unchanged size
and modification time since it was hashed, not bytes read again; it is WARN when any came from the cache,
PASS after `--full` (every byte read), WARN with `--no-checksums` (none checked). Leads no longer need
`--no-checksums`: the second verify of an unchanged tree reads no output again.

Waivers of the orchestrator (decision 0019 item 6): `verify` reads `coord/WAIVERS.md` as committed on
main (through git, from any worktree; a working-tree copy does not count) and waives every failure of
the manifest check of each run named there, whatever its date or kind; they are listed under
`runs-waived` with the reason. Format: one run id at the start of a line (plain, as a list item or as
the first cell of a table row, in backticks or not; either form of run id), then the reason; other
lines are ignored. Only the orchestrator writes the file; a track asks for a waiver in its outbox.

## nrpic-fetch-arxiv: arXiv and INSPIRE (decision 0015)

The only way to download from arXiv and INSPIRE; call the main checkout's copy from anywhere:
`python3 -I /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv ...` (`--help`).

| Mode | Fetches | Writes under `kb-data/` |
|---|---|---|
| `<id>...` | `export.arxiv.org/e-print/<id>` | `raw/arxiv/<key>/<vN>/source.bin`, `src/`; record `meta/arxiv/<key>.json` |
| `--pdf <id>...` | `export.arxiv.org/pdf/<id><vN>` (entries without TeX) | `raw/arxiv/<key>/<vN>/source.pdf`; `meta/arxiv-pdf/<key>.json` |
| `--meta [--service arxiv\|inspire\|both] <id>...` | arXiv API `export.arxiv.org/api/query` (batches of 20, at most 50), INSPIRE (10, at most 25) | `meta/arxiv-api/<key>.{xml,json}`, `meta/inspire/<key>.json`; answers as served in `batches/` |
| `--inspire-query "<q>"` | INSPIRE literature search | `meta/inspire/query/<sha16>.json` |
| `--check <id>...` | nothing (content checks of the store) | nothing |
| `--refusal-status` | nothing (is a service stopped? the markers' content) | nothing |

`<key>` is the id with `/` as `_`; `--ids-from FILE`, `--refresh`. Metadata lives where this
command writes it (decision 0016 item 6): `kb-data/meta/arxiv-api/<key>.{xml,json}` and
`kb-data/meta/inspire/<key>.json`, not `meta/arxiv/` (kb's inventory reads every file there as an
e-print record). One lock per service for the
machine (`locks/arxiv.lock`, `locks/inspire.lock`), three seconds between two requests, a
generic client name, no proxy or variable from the environment. Limits: download 512 MiB (PDF
200, metadata 32), gzip 2 GiB, 20000 members, 256 MiB per file, 1 GiB in all. Never recorded as
ok: an HTML or error page, an empty answer, a PDF without `%%EOF`, an API answer without the
requested ids, XML with a DOCTYPE. Gzipped PostScript stays `src/main.tex` (as before) with
`"content": "postscript"` and a hint to use `--pdf`.

Every request to arXiv, e-prints and PDFs included, goes to `export.arxiv.org`, the host the
service names for programmatic access (decision 0073 item 5); none goes to `arxiv.org`, there is no
fallback to it, and a redirect to another host is not followed (the download is recorded as
failed). **Stop on refusal** (decision 0073 item 5): a request answered with HTTP 403 writes the
service's marker, `/data/haiyangw/nrpic/locks/arxiv.refused` or
`/data/haiyangw/nrpic/locks/inspire.refused` (beside the locks of the main checkout, the same file
from every worktree), holding the UTC time, the service, the host and path of the refused request,
its ids (no query text), the status and reason, and how it is removed. While a marker exists the
command sends nothing to that service: every request to it is refused before sending, with a
`STOPPED` line naming the marker and exit status 77 (a 403 in the call: `REFUSED`, also 77); what
the store holds is still served and the other service is still asked (with arXiv stopped, metadata
come from INSPIRE: `--meta --service inspire`). Only a person removes a marker, by hand with
`rm` and its literal path: the orchestrator once, after reading the refusal (`--refusal-status`
prints it; exit 77 while a service is stopped, 0 otherwise); the user if a refusal repeats. The
command has no way to remove it, and its client name is never changed to get past a refusal.
Nobody of this program contacts arXiv or INSPIRE (CLAUDE.md rule 9); such steps are the group's.
Other failures (404, 5xx, a 429 that outlasts the retries, content checks) write no marker. Exit
status: 0 every id succeeded, 1 a failure recorded, 2 usage, 77 a service stopped.

## nrpic-env, the pre-commit hook

- `nrpic-env create [--no-kokkos]` makes `<worktree>/.venv` from `harness/env/uv.lock`; in a
  linked worktree it then checks out Kokkos by reference; in the main checkout it never touches
  Kokkos. `nrpic-env check` skips wt/ and the data roots of the main checkout.
- The machine file's default executables are those of the release named in CLAUDE.md
  (`.work/build_gpu_<version>`, `.work/build_cpu_<version>`); `--exe` chooses another, e.g. `scratch/core/exe/<branch>/` (0013).
- `harness/hooks/pre-commit` (brief 13.1) rejects files above 5 MB, added lines that look
  like secrets (documentation placeholders pass: EXAMPLE keys, runs like `abcdefgh`, a key
  header without key material), run manifests that are not JSON objects or whose run_id differs
  from the directory or whose `continuations` is malformed (the rules of nrpic-run, read from
  `harness/lib/nrpic_harness.py`), and paths outside `tracks/<ID>/` and main's OWNERSHIP on an owner's branch
  (main and `proposal/<ID>/<slug>` are exempt from the last check). In a conflicted merge it checks
  only what the resolution adds, not what main brings. Dry run over the history of every owner
  branch (wave 3a, `coord/digests/hook-dryrun.md`): `python3 -I harness/tests/precommit_dryrun.py
  [--ownership tip] [--json F]`, read-only.
- **Installed on 2026-11-20** for the main checkout and every worktree (decision 0019 item 5):
  `core.hooksPath = /data/haiyangw/nrpic/harness/hooks` in the common `.git/config`. The copy that
  runs is the main checkout's working-tree file, so a change to it acts on every agent at once
  (test it with `harness/tests/test_precommit.py` first). A clean `git merge` (`nrpic-ctx sync`),
  cherry-pick, revert and rebase do not run it; scratch repositories have their own configuration.
  `nrpic-doctor --rows git` checks it is installed and refuses a 6 MB file and a fake secret.
- If the hook refuses (message `pre-commit: commit rejected (harness/hooks/pre-commit, brief
  13.1)`): fix the commit. The escape rule of `CLAUDE.md` (section "Pause flag, restarts, load"):
  if the refused commit holds only paths your task names, copy the hook's message into your journal
  and into a request to orch, then commit that once with `--no-verify`; never bypass a refusal for
  size or for a secret. The harness helper reads journals and outboxes for such messages every hour
  and corrects the hook (with a test) when a legitimate class of commit is refused.

## Pause flag and nrpic-usage (decisions 0018, 0019)

`/data/haiyangw/nrpic/locks/PAUSE` exists while the account is close to a usage limit. Every agent
tests it before each step and at least every ten minutes; when it exists: start nothing new, commit,
write where you stopped as the last journal entry, return with status partial and "paused" first in
what is open (queued card jobs may finish by themselves). Every step must be restartable: after a
pause, a step whose deliverables are committed and pushed says "already complete". The flag is JSON
(`window`, `pct`, `resets_at`, `ts`, `threshold`); agents only test that it exists.

`harness/bin/nrpic-usage` (the orchestrator runs it; nobody else writes the flag):

| Command | What it does |
|---|---|
| `probe` | one minimal call on the small model; its `rate_limit_event` gives each window's utilisation and reset time; stored in `locks/usage.json`, appended to `locks/usage.log`; exit 3 without a reading |
| `show` | the last stored reading |
| `watch [--threshold 95] [--interval 240] [--near 90] [--near-interval 75] [--cycle]` | probes every interval (faster above --near); when the weekly OR the five-hour window reaches the threshold it writes `locks/PAUSE` and exits 0 (`PAUSE ...` line); six probes in a row without a reading count as at the threshold (decision 0018): flag with window `unknown`, exit 3. `--cycle`: instead of exiting, wait as `resume` does, remove the flag, watch again |
| `resume [--near 90] [--launch-max 90]` | waits for the flag, sleeps until the reset time of the window that tripped (+90 s), probes, and removes the flag when that window is below --near and every other window below --launch-max (decision 0018: nothing is launched above 90 per cent); a second window above --launch-max holds the flag, rewritten with that window's reset time (`HOLD ...`); prints `RESUME ...` and exits 0 |

Self-test `harness/tests/test_nrpic_usage.py`: recorded event streams, a simulated clock and a scratch
root passed to `Usage(...)` (the command line has no option for the root); no call reaches the
service and the live flag is left alone.

## Other commands

| Command | Purpose | Usage |
|---|---|---|
| `nrpic-run` | register, start, query, close and verify runs; budgets | above; `harness/bin/nrpic-run --help` |
| `nrpic-queue` | the shared card queue and its dispatcher (decision 0033) | above; `harness/bin/nrpic-queue --help` |
| `nrpic-env` | venv, Kokkos, builds, environment hash, `exec` with a clean environment | `harness/bin/nrpic-env --help` |
| `nrpic-stage` | the automated steps of the stage check | above; `harness/bin/nrpic-stage --help` |
| `nrpic-fetch-arxiv` | the only way to download from arXiv and INSPIRE | above |
| `nrpic-usage` | plan usage of the account; the pause flag `locks/PAUSE` | above (orchestrator) |

Templates (`harness/templates/`): STATUS, JOURNAL and JOURNAL-entry, HANDOFF, ADR,
STAGE_REPORT, outbox_message, run_manifest.json. Figure libraries: `harness/style/`.

## Tests

`harness/tests/test_ctx.py` builds a scratch repository with five owners under
`scratch/harness/` and checks the context commands (87 checks, about 30 s);
`harness/tests/acceptance_ctx.py` adds the read-only runs on the live repository and writes
`coord/digests/bootstrap.md`. `harness/tests/run-runs-config-tests` runs the self-tests of
nrpic-env (15), nrpic-run (103: orch's runs on main beside other agents, the one route with the Slurm stubs and the queue cap
of decision 0033, included), nrpic-queue (`test_nrpic_queue.py`, 108: fake Slurm, fake jobs the test releases;
the regressions of both reviews; the keeper reports and cancels nothing),
the style libraries
(10), nrpic-stage (50, the stage-check rehearsal, with the waivers of `coord/WAIVERS.md`), the hooks
(99), the proposed configuration (51), nrpic-fetch-arxiv (57, against a loopback server and a fake
opener with outgoing connections disabled: no request leaves the machine), the pre-commit hook
(25), its dry run over a history (`test_precommit_dryrun.py`, 9) and nrpic-usage (`test_nrpic_usage.py`, 25: recorded streams, simulated clock); each test's log is
kept in `scratch/harness/logs/`. Tests never touch the live branches: anything that needs
branches or worktrees of its own runs in a scratch repository.

## Plain git, if a command fails

| Purpose | Plain git |
|---|---|
| sync | `git merge --no-edit main` |
| read another owner's file | `git show <branch>:tracks/<ID>/STATUS.md` |
| messages to me | for each other owner's branch: `git ls-tree -r --name-only <branch> -- tracks/<owner>/outbox`, names containing `__to-<me>__` or `__to-all__` |
| send a message | write `tracks/<ID>/outbox/<UTC>__to-<owner>__<slug>.md` with the front matter of `harness/templates/outbox_message.md`, commit it |
