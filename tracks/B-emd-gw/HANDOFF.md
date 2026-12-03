# HANDOFF of B-emd-gw

Written for a reader with no memory of the last session (lead of batch 72, 2026-12-02 18:55-19:55 PST).

State in three lines: G0, G1, G2 signed. G3 open: steps 0-2 and M8 (256^3, 8 ppc) are read; G3-2,
G3-5 (M8) and K2 hold. The error budget of Delta R lacks only the Newtonian particle-mesh term of
the reference, whose run is going now. K3 (halo counts of M8) is not read. Nothing is in the card queue.
Owner: B-emd-gw, branch `track/B-emd-gw`, worktree `/data/haiyangw/nrpic/wt/B-emd-gw`.
Run next: `cd /data/haiyangw/nrpic/wt/B-emd-gw && git merge --no-edit main && harness/bin/nrpic-ctx inbox && git status --short && harness/bin/nrpic-run status | grep -E "030147|143118"`

Files to read first: `STATUS.md`; `stage/G3/OPEN.md` (what G3 lacks, the budget table with M8);
`g3/step2/JOURNAL.md` (entries 2026-12-02 19:00 predictions incl. PM-a..c, 19:07, 19:40 outcomes);
`scope/SCOPE_G3.md` A12 (R1-R4), A13; `DISK.md` (batch 72 section).

`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## Running when this session ended (both on processors; nothing on cards)

| What | State | How the next session closes and reads it |
|---|---|---|
| PM leg B-20261203-030147-148a354 (decision 0082 item 2; approved to outlive the session) | two members of `pop_newton128.athinput` at a 64^3 Fourier mesh, one core each: `$S/B-20261203-030147-148a354/newton_s014_pm64` (to t = 21.916) and `newton_s028_pm64` (to t = 14.75); started 19:01 PST; at t = 1.25 after 38 min, so about 11 h (s014) and 7.5 h (s028); restart files every 0.25 in t under each `rst/`; logs `s014.log`, `s028.log`, `run.log` | when `run.log` ends with `# exit=0`: `harness/bin/nrpic-run finish B-20261203-030147-148a354`. Then read it: `g3/step01/scripts/newton_wave.py` reads the seed-1 pair from its `MEMBERS` dict (fc4a2cf/newton_s014, 73b0662/newton_s028); add a `--members` switch (or a second dict) for the two 64^3 directories, run it registered with `--np 2` at ng 128 and 64, and form e_pm = |R^{N,wave}(PM 64) - R^{N,wave}(PM 128)| at a = 16, 25, 32, 49, 66; add e_pm to `budget.py`/`budget_m8.py`; judge PM-a..c (journal 19:00) with the figure looked at. If it died: `newton.NNNNN.rst` every 0.25 in t lets it continue with `athena -r` (same executable `.work/build_cpu_v06`). |
| `nrpic-run finish B-20261201-143118-79d4c7a` (M8's close), detached with `setsid nohup ionice -c3 nice` at the end of this session; log `$S/tmp/finish_M8.log` | hashes 0.86 TB at about 36 MB/s (several hours); a first, session-bound try was stopped after 17 min and left no cache | when the log says `finished`, the manifest is committed by the command itself on `track/B-emd-gw`; push it. If the process is gone without that line: start it again the same way (it hashes everything again). |

No card job of this owner is queued or running (decision 0080 item 4: nothing entered this batch).

## Decisions pending

- orch: two cores instead of one for the PM leg (outbox 20261203T034016Z); the approval said one
  core, about 13 h; the reference needs both amplitudes.
- user: the 74 restart files of M8 named by no reading (529 GiB; DISK.md batch 72, the list in
  `$S/B-20261203-030228-63008f6/m8_disk.json`, key `unnamed_paths`). Nothing is deleted by this owner.

## What remains for G3 (stage/G3/OPEN.md)

e_pm (PM leg); K3 (halo catalogue of M8: `population/scripts/analyze.py` `halo_catalog` loops over
halos with `np.nonzero(lab == h)` on 1.3e8 labels; sort the labels once (`np.argsort(lab)`,
`np.split`) before rerunning `analyze_gr.py --equal-mass --halos-only --halo-times 14,16,18,20,21`
on M8; compare `n_halos_common` with q0060's catalogue B-20261126-221911-a0531db
(`analysis_gr_m256gd.json`): 8, 13, 15, 15, 22); F256 (6-9 card-h); G3-8; note, ledger, verifier.

## Traps

- Read `date` before labelling a journal entry.
- Background tool tasks of a session die when the session ends: anything meant to outlive it is
  started with `nrpic-run submit --background` (new session) or `setsid nohup`.
- Cold memory-mapped reads of 256^3 dumps run at about 1 MB/s per process; read the file sequentially
  first (`read_m8.py --final` does). 87 dumps took 33 min with two processes.
- `cd X && (...) &` backgrounds the cd too; use absolute paths.
- `nrpic-ctx ack N` renumbers after each ack: ack by file name.
- Production runs need `--preregistered tracks/B-emd-gw/scope/SCOPE_G3.md#14`.
- `wave_seed.py`'s figure carries seed-1 overlays (labels wrong for seed 2); use its JSON.
